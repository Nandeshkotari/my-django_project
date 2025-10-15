
import requests
import json

# ✅ Attendance data
data = [
    {
        "student_id": 1,
        "date": "2025-10-06",
        "status": "ABSENT"
    },
    {
        "student_id": 2,
        "date": "2025-10-06",
        "status": "ABSENT"
    },
    {
        "student_id": 3,
        "date": "2025-10-06",
        "status": "ABSENT"
    }
]


url = "http://127.0.0.1:8000/student/attendance/mark/"
json_data = json.dumps(data)
response = requests.post(url, json=json_data)
print(response.json())
print(response.status_code)