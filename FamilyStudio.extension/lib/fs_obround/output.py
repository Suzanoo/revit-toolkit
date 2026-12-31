import os
import traceback
from pyrevit import DB
from . import engine as e
from .inputs import request


class Record(object):
    def __init__(self):
        self.events = []

    def add(self, stage, data):
        self.events.append((stage, data))


def available(project):
    return (project is not None and project.IsValidObject and not project.IsFamilyDocument
            and not project.IsReadOnly and not project.IsLinked and not project.IsModifiable)


def names(project):
    if not available(project):
        raise ValueError('Open a writable project or choose Save only.')
    return set(f.Name.lower() for f in e.all_of(project, DB.Family))


def execute(app, project, q, journal):
    result = dict(saved=False, loaded=False, error='', cleanup=False, path=q['path'])
    doc = None
    stage = 'Check the dimensions, file name and output folder.'
    try:
        e.prepare(app, journal)
        checked = request(q['raw'][0], q['raw'][1], e.BOUND,
                          os.path.dirname(q['path']), q['name'], q['template'], q['load'],
                          names(project) if q['load'] else set())
        e.require(checked==q, 'Destination mismatch')
        stage = 'Choose a compatible Metric Structural Column template with English references.'
        doc = app.NewFamilyDocument(q['template'])
        levels = e.template_levels(doc)
        stage = 'Could not build and verify this size. Check the dimensions and template.'
        uid = e.author(doc, levels, q, journal)
        stage = 'Save failed. Check folder permissions and file conflicts.'
        opts = DB.SaveAsOptions()
        opts.OverwriteExistingFile = False
        e.require(not os.path.exists(q['path']), 'File already exists')
        doc.SaveAs(q['path'], opts)
        result['saved'] = True
        result['uid'] = uid
        if q['load']:
            stage = 'Load not confirmed. Check the project and existing Families before retrying.'
            e.require(q['name'].lower() not in names(project), 'Name conflict')
            family = doc.LoadFamily(project)
            e.require(family is not None and family.Name == q['name'], 'Unexpected Family')
            result['loaded'] = True
    except Exception:
        journal.add('failure', traceback.format_exc())
        result['error'] = stage
        if not result['saved'] and os.path.exists(q['path']):
            result['error'] += ' A file exists at this path. Check it before use.'
    finally:
        if doc is not None:
            try:
                e.require(doc.Close(False), 'Close incomplete')
            except Exception:
                journal.add('cleanup', traceback.format_exc())
                result['cleanup'] = True
    return result
