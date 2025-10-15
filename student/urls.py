from django.urls import path
from . import views
urlpatterns = [
    path('studentreg/',views.StudentRegistrationView.as_view()),
    path('isteacher/',views.IsTeacher),
    path('link/',views.LinkparentToStudentView.as_view()),
    path('standards/',views.StandardListCreatView.as_view(),name="views.StandardListCreatView"),
    path("sections/",views.SectionListCreateView.as_view(),name="views.SectionListCreateView"),
    path("subjects/",views.SubjectListCreateView.as_view(),name="views.SubjectListCreateView"),

    path("attendance/mark/",views.AttendanceMarkView.as_view(),name="AttendanceMarkView"),
    path("attendance/student/<int:student_id>/",views.StudentAttendanceView.as_view(),name="StudentAttendanceView"),
    path("attendance/class/<int:section_id>/",views.ClassAttendanceView.as_view(),name="ClassAttendanceView"),
    path("attendance/principle/",views.AttendanceReportPrincipleView.as_view(),name="AttendanceReportPrincipleView"),
    path("attendancereport/",views.AttendanceReportPerentview.as_view())
]