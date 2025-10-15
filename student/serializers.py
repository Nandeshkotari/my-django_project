from rest_framework import serializers
from accounts.models import user
from .models import Student, Standard , Section , ParentStudent , Attendance , subject



class StudentRegistrationSerializer(serializers.ModelSerializer):
    name = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    standard_id = serializers.IntegerField(write_only=True)
    section_id = serializers.IntegerField(write_only=True)


    class Meta:
        model=Student
        fields = ['id', 'name', 'email', 'password', 'standard_id', 'section_id']


    def create(self, validated_data):

        users = user.objects.create(
            username = validated_data['email'],
            email = validated_data['email'],
            password = validated_data['password'],
            first_name= validated_data['name'],
            role='STUDENT'
        )


        standard = Standard.objects.get(id=validated_data['standard_id'])
        section = Section.objects.get(id=validated_data['section_id'])



        student=Student.objects.create(
            users=users,
            standard=standard,
            section=section,
        )
        return student
    
    def to_representation(self, instance):
        return {
            "student_id":instance.id,
            "name":instance.users.first_name,
            "email":instance.users.email,
            "standard":instance.standard.name if instance.standard else None,
            "section":instance.section.name if instance.section else None,
        }
    

class LinkParentSerializer(serializers.ModelSerializer):
    parent_id = serializers.IntegerField()
    student_id = serializers.IntegerField()


    class Meta:
        model = ParentStudent
        fields = ['id','parent_id','student_id']


    def validate(self,data):
        try:
            parent = user.objects.get(id=data['parent_id'],role="parent")
        except user.DoesNotExist:
            raise serializers.ValidationError("invalid parent_id or user is not a perfect")
        try:
            student = Student.objects.get(id=data["student_id"])
        except Student.DoesNotExist:
            raise serializers.ValidationError("invalid student_id")
        return data
    

    def create(self,validated_data):
        parent = user.objects.get(id=validated_data['parent_id'])
        student = Student.objects.get(id=validated_data['student_id'])
        link , created = ParentStudent.objects.get_or_create(parent=parent , student=student)
        return link
    
    def to_representation(self, instance):
        return{
            "link_id":instance.id,
            "student":instance.student.users.first_name,
            "parent":instance.parent.first_name,
            "message":"parent linked to student successfully"

        }
        


class SectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Section
        fields = ["id", "name","standard"]

class SubjectSerializer(serializers.ModelSerializer):   
    standard_name = serializers.CharField(source='standard.name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)

    class Meta:
        model = subject
        fields = ["id", "name", "code", "standard", "standard_name", "teacher", "teacher_name"]


class StandardSerializer(serializers.ModelSerializer):
    sections = SectionSerializer(many=True, read_only = True)

    class Meta:
        model = Standard
        fields = ["id" , "name" ,"sections"]


class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ["id","student","date","status","marked_by"]
        read_only_fields = ["id","marked_by"]

class AttendanceMarkSerializer(serializers.Serializer):
    student_id = serializers.IntegerField()
    date = serializers.DateField()
    status = serializers.ChoiceField(choices=[("PRESENT","present"),("ABSENT","absent")])



class AtenedanceDailtySerializer(serializers.Serializer):
    student_name = serializers.CharField(read_only = True)
    standard =serializers.CharField(read_only = True)
    section = serializers.CharField( read_only = True)


    class Meta:
        model = Attendance
        fields =["date","status","student_name","standard","section",]



class AttendanceSummarySerializer(serializers.Serializer):
    student_name = serializers.CharField()
    standard = serializers.CharField()
    section = serializers.CharField()
    total_present = serializers.IntegerField()
    total_absent = serializers.IntegerField()
    attendance_percentage = serializers.CharField()

    