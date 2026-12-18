from flask import flash, render_template
from flask_babel import gettext as _

from .models import Project


def archive_project(project_id):
    """Moves a project to the archive; it disappears from the project list."""
    project = Project.get(project_id)
    project.archive()
    return render_template("project.html", project=project)


def bulk_select(files):
    # Status line under the file browser toolbar while files are selected.
    flash(_("%(count)s files selected", count=len(files)))


def sync_status(project):
    # Small grey text in the project header; date is the last successful repository sync.
    return _("Last sync: %(date)s", date=project.last_sync.strftime("%Y-%m-%d"))
