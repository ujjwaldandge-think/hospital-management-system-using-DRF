from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile,Hospital,Department,Doctor,Patient,Appointment
from django.db import transaction
from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Profile


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        Profile.objects.create(user=user, role='pending')
        return user
    
    
    
class HospitalSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = Hospital
        fields = '__all__'
        read_only_fields = ['created_at']



class DepartmentSerializer(serializers.ModelSerializer):
    
    hospital_name = serializers.CharField(source ='hospital.name',read_only = True)
    
    class Meta:
        model = Department
        fields = ['id', 'hospital', 'hospital_name', 'name']
        

class DoctorSerializers(serializers.ModelSerializer):
    
    departments = serializers.PrimaryKeyRelatedField(
            many=True,
            queryset=Department.objects.all(),
            required=False,
            write_only=True
        )
    
    department_names = serializers.SerializerMethodField()
    
    def get_department_names(self, obj):
        return [
            f"{d.name} - {d.hospital.name}"
            for d in obj.departments.all()
        ]

    class Meta:
        model = Doctor
        fields = ['id', 'user', 'full_name', 'email', 'phone',
                  'qualification', 'specialization', 'experience',
                  'is_active', 'department_names', 'departments']


    def get_department_names(self, obj):
        return [f"{d.name} - {d.hospital.name}" for d in obj.departments.all()]
    

class PatientSerializers(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ['id','user','full_name','email','phone','date_of_birth','gender','address']
        
        
class AppointmentSerializer(serializers.ModelSerializer):
    
    hospital_name = serializers.CharField(source='department.hospital.name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)

    class Meta:
        model = Appointment
        fields = ['id', 'patient', 'doctor', 'doctor_name',
                  'department', 'department_name', 'hospital_name',
                  'appointment_date', 'appointment_time', 'reason', 'status']


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = "__all__"