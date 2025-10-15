from django.shortcuts import render
from rest_framework import generics,permissions
from .serializers import StudentRegistrationSerializer , LinkParentSerializer,SectionSerializer,StandardSerializer , AttendanceMarkSerializer, AttendanceSerializer, SubjectSerializer 
from .serializers import AttendanceSerializer
from .models import Student , ParentStudent , Standard , Section , Attendance,user , subject
from rest_framework.permissions import IsAuthenticated
from rest_framework import status 
from rest_framework.response import Response
import json
from django.http import JsonResponse


class IsTeacher(permissions.BasePermission):
    def has_permission(self,request,view):
        return request.user.is_authenticated and request.user.role in ["teacher"]
    

class StudentRegistrationView(generics.CreateAPIView):
    queryset= Student.objects.all()
    serializer_class = StudentRegistrationSerializer
    permission_classes = [IsTeacher]

class LinkparentToStudentView(generics.CreateAPIView):
    queryset = ParentStudent.objects.all()
    serializer_class = LinkParentSerializer
    permission_classes = [IsTeacher]


class StandardListCreatView(generics.ListCreateAPIView):
    queryset = Standard.objects.all()
    serializer_class = StandardSerializer
    permission_classes = [IsTeacher]

class SectionListCreateView(generics.ListCreateAPIView):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [IsTeacher]

class SubjectListCreateView(generics.ListCreateAPIView):
    queryset = subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [IsTeacher]


class AttendanceMarkView(generics.CreateAPIView):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceMarkSerializer
    permission_classes = [] 

    def post(self, request, *args, **kwargs):
        py_data = request.data
        many = isinstance(py_data, list)
        serializer = self.get_serializer(data=py_data, many=many)
        serializer.is_valid(raise_exception=True)

        records = []
        teacher = request.user if request.user.is_authenticated else user.objects.get(id=10)

        if many:
            for item in serializer.validated_data:
                student_id = int(item["student_id"])
                date = item["date"]
                status_ = item["status"]

                # update if exists, create if not
                attendance, created = Attendance.objects.update_or_create(
                    student_id=student_id,
                    date=date,
                    defaults={"status": status_, "marked_by": teacher}
                )
                records.append(attendance)
        else:
            item = serializer.validated_data
            attendance, created = Attendance.objects.update_or_create(
                student_id=int(item["student_id"]),
                date=item["date"],
                defaults={"status": item["status"], "marked_by": teacher}
            )
            records.append(attendance)
        return Response(
            AttendanceSerializer(records, many=True).data,
            status=status.HTTP_200_OK
        )
    
class StudentAttendanceView(generics.ListAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        student_id = self.kwargs["student_id"]


        if self.request.user.role == "STUDENT" and self.request.user.id != int(student_id):
            return Attendance.objects.none()
        
        return Attendance.objects.filter(student_id=student_id).order_by("-date")

class ClassAttendanceView(generics.ListAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [IsTeacher,IsAuthenticated]

    def get_queryset(self):
        section_id = self.kwargs["section_id"]
        section = Section.objects.get(id=section_id)
        date = self.request.query_params.get("date")
        user_ids = [student.users.id for student in Student.objects.filter(section=section)]


        students = user.objects.filter(id__in = user_ids,role="STUDENT")

        if date:
            return Attendance.objects.filter(student__in=students,date=date)
        return Attendance.objects.filter(student__in=students).order_by("-date")


def calculate_percentage(present,total_days):
    if total_days == 0:
        return "0%"
    return f"{round((present/total_days)*100,2)}%"



class AttendanceReportPrincipleView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self,request,*args,**kwargs):
        queryset = Attendance.objects.all()
        standard = request.query_params.get("standard")
        section = request.query_params.get("section")
        from_date = request.query_params.get("from_date")
        to_date = request.query_params.get("to_date")   
        if standard:
            std = Student.objects.get(name=standard)
            students = Student.objects.filter(standard=std)
            users = [student.user for student in students]
            queryset = queryset.filter(student_in = users)

        if section:
            sec = Section.objects.get(name=section)
            students = Student.objects.filter(section=sec)
            users = [student.user for student in students]
            queryset = queryset.filter(student_in = users)
        if from_date and to_date:
            queryset = queryset.filter(date_range = [from_date, to_date])

        summary_data = []
        student_ids = queryset.values_list("student_id",flat=True).distinct()

        for sid in student_ids:
            student_records = queryset.filter(student_id = sid)
            if not student_records.exists():
                continue
            users = student_records.first().student
            total_days = student_records.count()
            total_present = student_records.filter(status = "PRESENT").count()
            total_absent = student_records.filter(status = "ABSENT").count()
            student = Student.objects.get(users=users)
            summary_data.append({
                "student_name": f'{users.first_name} {users.last_name}',
                "standard" : student.standard.name,
                "section" : student.section.name,
                "total_present": total_present,
                "total_absent": total_absent,
                "attenadance_percentage " : calculate_percentage(total_present , total_days)   
            })
            total_students = len(student_ids)
            total_days = queryset.values("date").distinct().count()
            overall_present = queryset.filter(status="PRESENT").count()
            overall_percentage = calculate_percentage(overall_present,queryset.count())

            return Response(
                {
                    "summary":{
                        "total_students" : total_students,
                        "total_days" : total_days,
                        "average_attendance": overall_percentage
                    },
                    "records":summary_data
                }
            )


class AttendanceReportPerentview(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        parent = request.user
        linked_students = [ps.student for ps in ParentStudent.objects.filter(parent=parent)]
        from_date = request.query_params.get("from_date")
        to_date = request.query_params.get("to_date")

        data = []

        for student_ in linked_students:
            user = student_.users
            user_records = Attendance.objects.filter(student=user)

            if from_date and to_date:
                user_records = user_records.filter(date__range=[from_date, to_date])

            if not user_records.exists():
                continue

            total_days = user_records.count()
            total_present = user_records.filter(status="PRESENT").count()
            total_absent = user_records.filter(status="ABSENT").count()

            child_data = {
                "student_name": f"{student_.users.first_name} {student_.users.last_name}",
                "standard": student_.standard.name,
                "section": student_.section.name,
                "summary": {
                    "total_days": total_days,
                    "present": total_present,
                    "absent": total_absent,
                    "percentage": calculate_percentage(total_present, total_days)
                },
               "records": AttendanceMarkSerializer(user_records, many=True).data

            }

            data.append(child_data)

        return Response({"children": data})