# -*- coding: utf-8 -*-
import os
from pyrevit import forms
from System import Environment
from System.Windows import SystemParameters
from System.Windows.Controls import Canvas, TextBlock
from System.Windows.Shapes import Line, Rectangle
from System.Windows.Media import BrushConverter
from . import inputs, output, engine


def brush(color):
    return BrushConverter().ConvertFromString(color)


def draw(canvas, l, b, label):
    width = canvas.ActualWidth
    if width < 200:
        return
    x, y, w, h = inputs.preview(l, b, width, canvas.Height)
    blue, green = brush('#165EB6'), brush('#007368')

    def put(obj, left, top):
        Canvas.SetLeft(obj, left)
        Canvas.SetTop(obj, top)
        canvas.Children.Add(obj)

    def line(a, c, d, f, ink):
        put(Line(X1=a, Y1=c, X2=d, Y2=f, Stroke=ink, StrokeThickness=1.2), 0., 0.)

    def caption(value, cx, cy, ink):
        t = TextBlock(Text=value, Foreground=ink, FontSize=13.)
        from System.Windows import Size
        t.Measure(Size(1000., 100.))
        put(t, max(0., min(cx-t.DesiredSize.Width/2., width-t.DesiredSize.Width)), cy-10.)

    put(Rectangle(Width=w, Height=h, RadiusX=h/2., RadiusY=h/2.,
                  Fill=brush('#DCEAF2'), Stroke=brush('#143F5F'), StrokeThickness=1.5), x, y)
    line(x, 28, x+w, 28, blue)
    for end in (x, x+w):
        line(end, 23, end, y+h/2., blue)
        line(end-4, 32, end+4, 24, blue)
    right = x+w+17
    line(right, y, right, y+h, green)
    for end in (y, y+h):
        line(x+w-h/2., end, right+5, end, green)
        line(right-4, end+4, right+4, end-4, green)
    a, btext = label[:-3].split(u' \u00d7 ')
    caption('L  '+a, x+w/2., 14, blue)
    caption('B  '+btext, right+42, y+h/2., green)


class Creator(forms.WPFWindow):
    def __init__(self, app, project):
        forms.WPFWindow.__init__(self, os.path.join(os.path.dirname(__file__), 'window.xaml'))
        self.MaxHeight = SystemParameters.WorkArea.Height-16
        self.MaxWidth = SystemParameters.WorkArea.Width-16
        self.order = None
        self.bound = engine.threshold(app.ShortCurveTolerance*engine.MM)
        self.existing = set()
        self.AlsoLoad.IsEnabled = output.available(project)
        if self.AlsoLoad.IsEnabled:
            self.existing = output.names(project)
        else:
            self.AlsoLoad.ToolTip = 'Open a writable project to enable loading.'
        try:
            template = inputs.discover(app.FamilyTemplatePath)
        except Exception:
            template = ''
        self.path(self.TemplateBox, template)
        self.path(self.FolderBox, Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments))
        self.PickTemplate.Click += self.template
        self.PickFolder.Click += self.folder
        self.Build.Click += self.submit
        for field in (self.LongBox, self.WideBox, self.FamilyBox):
            field.TextChanged += self.refresh
        self.AlsoLoad.Checked += self.refresh
        self.AlsoLoad.Unchecked += self.refresh
        self.Diagram.SizeChanged += self.refresh
        self.Loaded += self.refresh
        self.refresh()

    def path(self, field, value):
        if value:
            field.Text = value
            field.ToolTip = value
            field.CaretIndex = len(value)
            field.ScrollToEnd()

    def template(self, sender, args):
        self.path(self.TemplateBox, forms.pick_file(file_ext='rft', title='Choose Metric Structural Column.rft'))
        self.refresh()

    def folder(self, sender, args):
        self.path(self.FolderBox, forms.pick_folder(title='Save Family in folder'))
        self.refresh()

    def refresh(self, *args):
        self.Build.IsEnabled = False
        self.Diagram.Children.Clear()
        self.TypeBox.Text = ''
        try:
            a, b = self.LongBox.Text, self.WideBox.Text
            l, w, name = inputs.size(a, b, self.bound)
            self.TypeBox.Text = name
            draw(self.Diagram, l, w, name)
            q = inputs.request(a, b, self.bound, self.FolderBox.Text, self.FamilyBox.Text,
                               self.TemplateBox.Text, bool(self.AlsoLoad.IsChecked), self.existing)
        except (ValueError, OSError, IOError) as exc:
            self.Notice.Text = engine.text(exc)
            return None
        self.Notice.Text = ''
        self.Build.IsEnabled = True
        return q

    def submit(self, *args):
        self.order = self.refresh()
        if self.order:
            self.Close()


def launch(ui):
    app = ui.Application
    if str(app.VersionNumber) != '2026':
        forms.alert('Family Studio requires Revit 2026.')
        return
    project = ui.ActiveUIDocument.Document if ui.ActiveUIDocument else None
    win = Creator(app, project)
    win.ShowDialog()
    if not win.order:
        return
    result = output.execute(app, project, win.order, output.Record())
    if result['saved']:
        msg = 'Saved and loaded' if result['loaded'] else 'Saved'
    else:
        msg = 'Family creation did not finish'
    msg += u'\n'+result['path']+u'\n'+result['error']
    if result['cleanup']:
        msg += '\nThe temporary Family document may still be open.'
    forms.alert(msg, title='Family Studio')
