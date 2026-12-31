# -*- coding: utf-8 -*-
"""R4C native authoring and geometric checks."""
from pyrevit import DB
import math, traceback
try:
    text_type = unicode
except NameError:
    text_type = str

def text(x):
    try:
        return text_type(x)
    except Exception:
        try:
            return repr(x)
        except Exception:
            return '<unprintable>'

def primitive(x):
    if x is None or isinstance(x,(bool,int,float,text_type)):
        return x
    if isinstance(x,dict):
        return dict((text(k),primitive(v)) for k,v in x.items())
    if isinstance(x,(tuple,list)):
        return [primitive(v) for v in x]
    return text(x)

def read(fn):
    try:
        return primitive(fn())
    except Exception as e:
        return {'unavailable':text(e),'exception':type(e).__name__}

def profile(l,b):
    if not (0<b<l and l<float('inf')):
        raise ValueError('Require finite L > B > 0')
    r=b/2.0
    c=(l-b)/2.0
    return [(-c,r),(c,r),(c,-r),(-c,-r),(l/2.0,0),(-l/2.0,0)]

def expected(l,b,h):
    return ((l-b)*b+math.pi*b*b/4.0)*h/1.e9

def create(d,host=None):
    pts=[DB.XYZ(x/304.8,y/304.8,0.0) for x,y in profile(1800.,800.)]
    a,b,c,e,right,left=pts
    ring=DB.CurveArray()
    for curve in (DB.Line.CreateBound(a,b),DB.Arc.Create(b,c,right),
                  DB.Line.CreateBound(c,e),DB.Arc.Create(e,a,left)):
        ring.Append(curve)
    loops=DB.CurveArrArray()
    loops.Append(ring)
    plane=DB.SketchPlane.Create(d,host.GetPlaneReference()) if host is not None else DB.SketchPlane.Create(d,DB.Plane.CreateByNormalAndOrigin(DB.XYZ.BasisZ,DB.XYZ.Zero))
    txsolid=d.FamilyCreate.NewExtrusion(True,loops,plane,3500.0/304.8)
    d.Regenerate()
    return txsolid.UniqueId

class Rejected(Exception):
    pass

def transaction(d,action,rollback=False,audit=None):
    t=DB.Transaction(d,'Family Studio - Obround')
    if t.Start()!=DB.TransactionStatus.Started:
        raise RuntimeError('Start failed')
    handler=None
    try:
        handler=FailureGuard()
        if audit is not None:
            handler.audit=audit
        opts=t.GetFailureHandlingOptions()
        opts.SetClearAfterRollback(True)
        opts.SetFailuresPreprocessor(handler)
        t.SetFailureHandlingOptions(opts)
        result=action()
        if rollback:
            if t.RollBack()!=DB.TransactionStatus.RolledBack:
                raise RuntimeError('Rollback incomplete')
        elif t.Commit()!=DB.TransactionStatus.Committed:
            if handler.errors and t.GetStatus()==DB.TransactionStatus.RolledBack:
                raise Rejected(text(handler.errors))
            raise RuntimeError('Commit incomplete')
        return result
    finally:
        if t.GetStatus()==DB.TransactionStatus.Started:
            require(t.RollBack()==DB.TransactionStatus.RolledBack,'Rollback failed')
        if audit is None and handler and handler.audit:
            JOURNAL.add('transaction-messages',handler.audit)
            NONPROBE.extend(handler.audit)

MM=304.8
TOL=0.1

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def all_of(d,cls):
    return list(DB.FilteredElementCollector(d).OfClass(cls))

def category(f):
    require(int(f.FamilyCategory.Id.Value)==int(DB.BuiltInCategory.OST_StructuralColumns)
            and text(f.FamilyPlacementType)=='TwoLevelsBased','Unexpected category/placement')

def solids(geometry):
    for g in geometry:
        if isinstance(g,DB.Solid) and g.Faces.Size and g.Volume>0:
            yield g
        elif isinstance(g,DB.GeometryInstance):
            for s in solids(g.GetInstanceGeometry()):
                yield s

def limits(volume,height,l=1800,b=800):
    target=expected(l,b,height)
    limit=expected(l+TOL,b+TOL,height+TOL)-target
    return target,limit,abs(volume-target)<=limit

def geometry(element,z0,z1,j,tag,l=1800,b=800,origin=0.):
    require(l>b>0,'Invalid expected dimensions')
    r=b/2.
    c0=(l-b)/2.
    tip=l/2.

    opt=DB.Options()
    opt.DetailLevel=DB.ViewDetailLevel.Fine
    ss=list(solids(element.get_Geometry(opt)))
    require(len(ss)==1,'Expected one positive solid, found '+str(len(ss)))
    s=ss[0]
    fs=list(s.Faces)
    planes=[f for f in fs if isinstance(f,DB.PlanarFace)]
    cyl=[f for f in fs if isinstance(f,DB.CylindricalFace)]
    caps=sorted([f.Origin.Z*MM for f in planes if abs(f.FaceNormal.Z)>0.999999])
    sides=sorted([f.Origin.Y*MM for f in planes if abs(f.FaceNormal.Y)>0.999999])
    centers=sorted([(f.Origin.X*MM-origin,f.Origin.Y*MM,abs(f.Axis.Z)) for f in cyl])
    joints=[]
    arcs=[]
    lines=[]
    for edge in s.Edges:
        c=edge.AsCurve()
        if isinstance(c,DB.Arc):
            for i in (0,1):
                pt=c.GetEndPoint(i)
                tan=c.ComputeDerivatives(float(i),True).BasisX.Normalize()
                joints.append((pt.X*MM-origin,pt.Y*MM,pt.Z*MM,abs(tan.X)))
            arcs.append([c.Radius*MM,c.Length*MM,c.Evaluate(0.5,True).X*MM-origin])
        elif isinstance(c,DB.Line) and abs(c.Direction.X)>0.999999:
            lines.append(c.Length*MM)
    v=s.Volume*0.3048**3
    target,limit,vol_ok=limits(v,z1-z0,l,b)
    def near(a,b):
        return len(a)==len(b) and all(abs(x-y)<=TOL for x,y in zip(a,b))
    targets=[(x,y,z) for x in (-c0,c0) for y in (-r,r) for z in (z0,z1)]
    tangent=(len(joints)==8 and all(any(near(q[:3],t) and q[3]>0.999999 for q in joints) for t in targets))
    shape=(tangent and len(fs)==6 and len(planes)==4 and len(centers)==2 and
           near(caps,[z0,z1]) and near(sides,[-r,r]) and
           near([p[0] for p in centers],[-c0,c0]) and
           all(abs(y)<=TOL and axis>0.999999 for x,y,axis in centers)
           and near(lines,[l-b]*4) and near(sorted(a[2] for a in arcs),[-tip,-tip,tip,tip])
           and all(abs(a[0]-r)<=TOL and abs(a[1]-math.pi*r)<=TOL for a in arcs))
    j.add(tag,dict(tangent=tangent,joints=joints,expected_L_B=[l,b],origin_x=origin,caps_mm=caps,expected_z_mm=[z0,z1],sides_mm=sides,centers_x_y_axis=centers,
        arcs_r_length_midX=arcs,straight_mm=lines,volume=v,target=target,volume_limit=limit,
        shape_ok=shape,volume_ok=vol_ok))
    return shape and vol_ok

def core(element,j):
    ss=list(solids(element.get_Geometry(DB.Options())))
    require(len(ss)==1,'Expected one solid')
    s=ss[0]
    kinds=sorted(text(f.GetType().Name) for f in s.Faces)
    v=s.Volume*0.3048**3
    target,limit,ok=limits(v,3500.)
    j.add('solid',dict(volume=v,target=target,limit=limit,faces=kinds))
    require(ok and kinds==['CylindricalFace']*2+['PlanarFace']*4,'Core volume or topology mismatch')

def step(d,j,name,fn):
    try:
        transaction(d,fn)
    except Exception:
        j.add(name+'-failed',traceback.format_exc())
        if d.IsModifiable or not d.IsValidObject:
            raise
        return False
    j.add(name,'committed')
    return True

def make_type(d):
    fm=d.FamilyManager
    if fm.CurrentType is None:
        fm.NewType('1800 x 800 mm')
    else:
        if fm.CurrentType.Name!='1800 x 800 mm':
            fm.RenameCurrentType('1800 x 800 mm')

def param(fm,name):
    return next(p for p in fm.Parameters if p.Definition.Name==name)

def driver(p):
    return (not p.IsInstance and not p.IsReadOnly and not p.Formula and
            p.Definition.GetGroupTypeId()==DIM_GROUP and
            p.Definition.GetDataType()==DB.SpecTypeId.Length)

def threshold(short_mm):
    require(0 < short_mm < 100, 'Unexpected host curve tolerance')
    return math.ceil(short_mm*1000000.0)/1000000.0

def half_formula(short_mm):
    # Valid branch: multiplication by one. Invalid branch has no real
    # result, so it cannot supply a substitute length to the sketch.
    t='%.6f mm' % threshold(short_mm)
    return '((L - B) / 2) * sqrt(if(and(L > B + %s, B > %s), 1, -1))' % (t,t)

def constraint_state(d):
    # Compare identities in a single document, never across document copies.
    result={}
    for name,cls in [('extrusions',DB.Extrusion),('planes',DB.ReferencePlane),
                     ('dims',DB.Dimension)]:
        result[name]=sorted([text(x.UniqueId) for x in all_of(d,cls)])
    sketches=[]
    for ex in all_of(d,DB.Extrusion):
        sk=ex.Sketch
        part=[d.GetElement(i) for i in sk.GetAllElements()]
        if len([x for x in part if isinstance(x,DB.ModelCurve)])!=4:
            part=[d.GetElement(c.Reference.ElementId) for loop in sk.Profile for c in loop]
        sketches.extend(part)
    result['curves']=sorted(text(x.UniqueId) for x in sketches if isinstance(x,DB.ModelCurve))
    result['locked']=sorted(text(x.UniqueId) for x in all_of(d,DB.Dimension)
        if read(lambda:x.NumberOfSegments)==0 and read(lambda:x.IsLocked) is True)
    result['labels']=sorted([(text(x.UniqueId),text(read(lambda:x.FamilyLabel.Definition.Name if x.FamilyLabel else '')))
                             for x in all_of(d,DB.Dimension)])
    result['params']=[(n,text(param(d.FamilyManager,n).Formula)) for n in ('L','B','HalfStraight')]
    return result

def failure_record(msg):
    return dict(severity=text(msg.GetSeverity()),description=text(msg.GetDescriptionText()),
        guid=read(lambda:text(msg.GetFailureDefinitionId().Guid)),
        failing=read(lambda:[text(i) for i in msg.GetFailingElementIds()]),
        additional=read(lambda:[text(i) for i in msg.GetAdditionalElementIds()]),
        resolution=read(lambda:text(msg.GetCurrentResolutionType())))

def section(d,j):
    fm=d.FamilyManager
    group=DIM_GROUP
    def rename():
        for old,new in [('Width','L'),('Depth','B')]:
            p=param(fm,old)
            fm.RenameParameter(p,new)
            param(fm,new).Definition.SetGroupTypeId(group)
        d.Regenerate()
        require(all(driver(param(fm,n)) for n in ('L','B')),'Parameter group or type mismatch')
    def relabel():
        for old,new,v in [('Width','L',1800.),('Depth','B',800.)]:
            oldp=param(fm,old)
            refs=[]
            for dim in all_of(d,DB.Dimension):
                try:
                    if dim.FamilyLabel and dim.FamilyLabel.Id==oldp.Id:
                        refs.append(dim)
                except Exception:
                    continue
            require(refs,'No existing label for '+old)
            p=fm.AddParameter(new,group,DB.SpecTypeId.Length,False)
            fm.Set(p,v/MM)
            for dim in refs:
                dim.FamilyLabel=p
            fm.RemoveParameter(oldp)
    if not step(d,j,'reuse-labels',rename):
        transaction(d,relabel)
    def init():
        for n,v in [('L',1800.),('B',800.)]:
            p=param(fm,n)
            require(driver(p),'Expected editable Dimensions parameter '+n)
            fm.Set(p,v/MM)
        d.Regenerate()
        refs=planes(d)
        require(abs((refs['Right'].BubbleEnd.X-refs['Left'].BubbleEnd.X)*MM-1800)<TOL and
                abs(abs(refs['Back'].BubbleEnd.Y-refs['Front'].BubbleEnd.Y)*MM-800)<TOL,
                'Unexpected template dimension mapping')
        h=fm.AddParameter('HalfStraight',DB.GroupTypeId.Constraints,DB.SpecTypeId.Length,False)
        fm.SetFormula(h,half_formula(BOUND))
    transaction(d,init)
    inspect_params(d,j,'family-parameters')

def inspect_params(d,j,stage):
    fm=d.FamilyManager
    names=[p.Definition.Name for p in fm.Parameters]
    j.add(stage,[dict(name=n,group=param(fm,n).Definition.GetGroupTypeId().TypeId,
                      formula=param(fm,n).Formula,instance=param(fm,n).IsInstance,
                      value=fm.CurrentType.AsDouble(param(fm,n))*MM) for n in ['L','B','HalfStraight']])
    require(param(fm,'HalfStraight').Formula,'Missing domain formula')
    require(all(names.count(n)==1 and driver(param(fm,n)) for n in ('L','B')) and
            'Width' not in names and 'Depth' not in names,'Conflicting or locked dimensions')

def planes(d):
    return dict((x.Name,x) for x in all_of(d,DB.ReferencePlane))

def constraints(d,uid,method,j):
    view=next(v for v in all_of(d,DB.View) if not v.IsTemplate and v.ViewType==DB.ViewType.FloorPlan)
    ex=d.GetElement(uid)
    sk=ex.Sketch
    curves=[d.GetElement(i) for i in sk.GetAllElements()]
    curves=[x for x in curves if isinstance(x,DB.ModelCurve)]
    if len(curves)!=4:
        curves=[d.GetElement(c.Reference.ElementId) for loop in sk.Profile for c in loop]
    def endpoint(item,i):
        c=item.GeometryCurve
        try:
            ref=c.GetEndPointReference(i)
            if ref is not None:
                return ref
        except Exception:
            pass
        options=DB.Options()
        options.ComputeReferences=True
        g=next(x for x in item.get_Geometry(options) if isinstance(x,DB.Line))
        idx=min((0,1),key=lambda k:g.GetEndPoint(k).DistanceTo(c.GetEndPoint(i)))
        return g.GetEndPointReference(idx)
    arcs=[x for x in curves if isinstance(x.GeometryCurve,DB.Arc)]
    lines=[x for x in curves if isinstance(x.GeometryCurve,DB.Line)]
    require(len(arcs)==2 and len(lines)==2,'Expected four native profile curves')
    refs=planes(d)
    middle=refs['Center (Left/Right)'].GetReference()
    helper=param(d.FamilyManager,'HalfStraight')
    fc=d.FamilyCreate
    def label(point,y):
        require(point is not None,'No dimensionable point reference')
        ra=DB.ReferenceArray()
        ra.Append(middle)
        ra.Append(point)
        axis=DB.Line.CreateBound(DB.XYZ(-4.,y,0.),DB.XYZ(4.,y,0.))
        dim=fc.NewLinearDimension(view,axis,ra)
        require(dim is not None,'No dimension created')
        dim.FamilyLabel=helper
    def horizontal(y):
        return min([refs['Front'],refs['Back']],key=lambda p:abs(p.BubbleEnd.Y-y)).GetReference()
    require(method=='center-end-face','Unverified constraint method')
    opt=DB.Options()
    opt.ComputeReferences=True
    s=next(solids(ex.get_Geometry(opt)))
    sides=[f for f in s.Faces if isinstance(f,DB.PlanarFace) and abs(f.FaceNormal.Y)>0.999999]
    require(len(sides)==2,'No straight side faces')
    for side in sides:
        fc.NewAlignment(view,horizontal(side.Origin.Y),side.Reference)
    d.Regenerate()
    for a in arcs:
        curve=a.GeometryCurve
        sign=1 if curve.Center.X>0 else -1
        ends=[]
        for i in (0,1):
            pt=curve.GetEndPoint(i)
            line=min(lines,key=lambda item:abs(item.GeometryCurve.GetEndPoint(0).Y-pt.Y))
            idx=min((0,1),key=lambda k:line.GeometryCurve.GetEndPoint(k).DistanceTo(pt))
            require(line.GeometryCurve.GetEndPoint(idx).DistanceTo(pt)<1.e-6,'Disconnected sketch')
            ends.append((line,idx))
        center=a.CenterPointReference
        if center is None:
            a.CenterPointVisible=True
            d.Regenerate()
            center=a.CenterPointReference
        label(center,sign*3.2)
        for k,(line,idx) in enumerate(ends):
            label(endpoint(line,idx),sign*(3.8+k*0.6))
    d.Regenerate()
    j.add('constraints',method)

def bind(d,uid,level,sign,method):
    view=next(v for v in all_of(d,DB.View) if not v.IsTemplate and v.ViewType==DB.ViewType.Elevation)
    opt=DB.Options()
    opt.ComputeReferences=True
    ex=d.GetElement(uid)
    solid=next(solids(ex.get_Geometry(opt)))
    face=next(f for f in solid.Faces if isinstance(f,DB.PlanarFace) and sign*f.FaceNormal.Z>0.999999)
    ref=level.GetPlaneReference() if method==0 else DB.Reference(level)
    require(abs(face.Origin.Z-level.Elevation)*MM<TOL,'Level and face do not coincide')
    d.FamilyCreate.NewAlignment(view,ref,face.Reference)

def warn(d,j,key):
    rows=[x.GetDescriptionText() for x in d.GetWarnings()]
    j.add(key,rows)
    return len(rows)

def prepare(app,j):
    global DB, FailureGuard, DIM_GROUP, BOUND, JOURNAL, NONPROBE
    class Guard(DB.IFailuresPreprocessor):
        def __init__(self):
            self.errors=[]
            self.audit=[]
        def PreprocessFailures(self,accessor):
            for msg in accessor.GetFailureMessages():
                self.audit.append(failure_record(msg))
                if msg.GetSeverity()==DB.FailureSeverity.Error:
                    self.errors.append(msg.GetDescriptionText())
            if self.errors:
                return DB.FailureProcessingResult.ProceedWithRollBack
            return DB.FailureProcessingResult.Continue
    FailureGuard=Guard
    JOURNAL=j
    NONPROBE=[]
    BOUND=threshold(app.ShortCurveTolerance*MM)
    DIM_GROUP=DB.GroupTypeId.Geometry
    if 'English' in text(app.Language) and DB.LabelUtils.GetLabelForGroup(DIM_GROUP)!='Dimensions':
        DIM_GROUP=next(g for g in DB.ParameterUtils.GetAllBuiltInGroups()
                       if DB.LabelUtils.GetLabelForGroup(g)=='Dimensions')


def template_levels(d):
    category(d.OwnerFamily)
    lo,hi=sorted(all_of(d,DB.Level),key=lambda x:x.Elevation)
    require(abs(lo.Elevation)*MM<TOL and hi.Elevation>lo.Elevation,'Unexpected levels')
    require(not any(isinstance(x,(DB.GenericForm,DB.FamilyInstance,DB.DirectShape,DB.ImportInstance))
                    for x in DB.FilteredElementCollector(d).WhereElementIsNotElementType()),'Use an empty template')
    fm=d.FamilyManager
    names=set(p.Definition.Name for p in fm.Parameters)
    require(not names.intersection(['L','B','HalfStraight']) and fm.Types.Size<=1,'Conflicting types or parameters')
    for n in ['Width','Depth']:
        p=param(fm,n)
        require(not p.IsInstance and p.Definition.GetDataType()==DB.SpecTypeId.Length,'Unexpected parameter')
    require(set(['Front','Back','Left','Right','Center (Left/Right)']).issubset(planes(d)),'Missing planes')
    views=set(v.ViewType for v in all_of(d,DB.View) if not v.IsTemplate)
    require(DB.ViewType.FloorPlan in views and DB.ViewType.Elevation in views,'Missing views')
    return lo,hi


def author(d,levels,q,j):
    lo,hi=levels
    transaction(d,lambda:make_type(d))
    section(d,j)
    transaction(d,lambda:setattr(hi,'Elevation',3500./MM))
    uid=transaction(d,lambda:create(d,lo))
    core(d.GetElement(uid),j)
    transaction(d,lambda:bind(d,uid,hi,1,0))
    transaction(d,lambda:constraints(d,uid,'center-end-face',j))
    graph=constraint_state(d)
    fm=d.FamilyManager
    values=[('L',q['l']),('B',q['b'])]
    def resize():
        for n,v in (values if q['l']>=1800 else reversed(values)):
            fm.Set(param(fm,n),v/MM)
        fm.RenameCurrentType(q['initial'])
        d.Regenerate()
    transaction(d,resize)
    inspect_params(d,j,'output')
    require(fm.CurrentType.Name==q['initial'] and all(abs(fm.CurrentType.AsDouble(param(fm,n))*MM-v)<1.e-6
            for n,v in values),'Type mismatch')
    require(graph==constraint_state(d),'Constraint change')
    j.add('verified-graph',graph)
    require(geometry(d.GetElement(uid),0,3500,j,'created',q['l'],q['b']),'Shape mismatch')
    require(not warn(d,j,'warnings') and not NONPROBE,'Review native messages')
    return uid
