from sqladmin import ModelView
from app.db.models import Applicant, Application


class ApplicantAdmin(ModelView, model=Applicant):
    name = "Абитуриент"
    name_plural = "Абитуриенты"

    column_list = [Applicant.id, Applicant.consent, Applicant.physics,
                   Applicant.russian, Applicant.math, Applicant.achievement, Applicant.total]
    column_searchable_list = [Applicant.id]
    column_sortable_list = [Applicant.id, Applicant.consent, Applicant.total]
    column_default_sort = [(Applicant.total, True)]

    can_create = False
    can_edit = False
    can_delete = False
    can_view_details = True


class ApplicationAdmin(ModelView, model=Application):
    name = "Заявление"
    name_plural = "Заявления"

    column_list = [Application.id, Application.applicant_id, Application.program, Application.priority]
    column_searchable_list = [Application.applicant_id, Application.program]
    column_sortable_list = [Application.id, Application.program, Application.priority]

    can_create = False
    can_edit = False
    can_delete = False
    can_view_details = True
