from flask import Flask,make_response
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource,Api,marshal_with,reqparse,fields
from werkzeug.exceptions import HTTPException
import json

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///test.db"
db = SQLAlchemy()
db.init_app(app)
# app.app_context().push()
api = Api(app)

class Student(db.Model):
    __tablename__ = "student"
    student_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    roll_no = db.Column(db.Integer,nullable=False,unique=True)
    first_name = db.Column(db.String(50),nullable=False)
    last_name = db.Column(db.String(50))

    courses = db.relationship("Course",backref="student",secondary="enrollment",cascade = "all,delete")


class Course(db.Model):
    __tablename__ = "course"
    course_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    course_name = db.Column(db.String(50),nullable=False)
    course_code = db.Column(db.String(50),nullable=False,unique = True)
    course_description = db.Column(db.String(50))


class Enrollment(db.Model):
    __tablename__ = "enrollment"
    enrollment_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    student_id = db.Column(db.Integer,db.ForeignKey("student.student_id"),nullable=False)
    course_id = db.Column(db.Integer,db.ForeignKey("course.course_id"),nullable=False)


with app.app_context():
    db.create_all()

# exception handling
class FoundError(HTTPException):
    def __init__(self, status_code, message = ""):
        self.response = make_response(message,status_code)
        
class NotGivenError(HTTPException):
    def __init__(self, status_code,error_code,error_message):
        message = {"error_code":error_code,"error_message":error_message}
        self.response = make_response(json.dumps(message),status_code)

# output fields

student_fields = {
    "student_id":fields.Integer,
    "first_name":fields.String,
    "last_name":fields.String,
    "roll_no":fields.Integer,

}
course_fields = {
    "course_id":fields.Integer,
    "course_name":fields.String,
    "course_code":fields.String,
    "course_description":fields.String
}

# parser

course_parse = reqparse.RequestParser()
course_parse.add_argument("course_name")
course_parse.add_argument("course_code")
course_parse.add_argument("course_description")

student_parse = reqparse.RequestParser()
student_parse.add_argument("roll_no")
student_parse.add_argument("first_name")
student_parse.add_argument("last_name")

enrollment_parse = reqparse.RequestParser()
enrollment_parse.add_argument("course_id")


# apis
class CourseAPI(Resource):
    @marshal_with(course_fields)
    def get(self,course_id):
        course = Course.query.filter_by(course_id = course_id).first()
        if course is None:
            raise FoundError(400,"Course not found")
        return course
    
    @marshal_with(course_fields)
    def post(self):
        args = course_parse.parse_args()
        course_name = args.get("course_name",None)
        course_code = args.get("course_code",None)
        course_description = args.get("course_description",None)
        if course_name is None:
            raise NotGivenError(status_code=400,error_code="COURSE001",error_message="Course name is required")
        if course_code is None:
            raise NotGivenError(status_code=400,error_code="COURSE002",error_message="Course code is required")
        
        course = Course.query.filter(Course.course_code == course_code).first()
        if course is not None:
            course = Course(course_name = course_name,course_code = course_code,course_description = course_description)
            db.session.add(course)
            db.session.commit()
            return course,201
        else:
            raise FoundError(status_code=400)

    @marshal_with(course_fields)
    def put(self,course_id):
        course  =  Course.query.filter_by(course_id = course_id).first()
        if course is None:
            raise FoundError(400,"Course not found")
        args = course_parse.parse_args()
        course_name = args.get("course_name",None)
        course_code = args.get("course_code",None)
        course_description = args.get("course_description",None)
        if course_name is not None:
            raise NotGivenError(status_code=400,error_code="COURSE001",error_message="Course name is required")
        elif course_name is not None:
            raise NotGivenError(status_code=400,error_code="COURSE002",error_message="Course code is required")
        else:
            course.course_name = course_name
            course.course_code = course_code
            course.course_description = course_description
            db.session.add(course)
            db.session.commit()
            return course
        
    def delete(self,course_id):
        course = Course.query.filter_by(course_id = course_id).first()
        if course is None:
            raise FoundError(400,"Course not found")
        db.session.delete(course)
        db.session.commit()
        return "",200


class StudentAPI(Resource):
    @marshal_with(student_fields)
    def get(self,student_id):
        student = Student.query.filter_by(Student.student_id == Student.student_id).first()
        if student is None:
            raise FoundError(400,"Student not found")
        return student
    @marshal_with(student_fields)
    def post(self):
        args = student_parse.parse_args()
        roll_no = args.get("roll_no",None)
        first_name = args.get("first_name",None)
        last_name = args.get("last_name",None)
        if roll_no is None:
            raise NotGivenError(status_code=400,error_code="STUDENT001",error_message="Roll no is required")
        if first_name is None:
            raise NotGivenError(status_code=400,error_code="STUDENT002",error_message="First name is required")
        
        student = Student(roll_no = roll_no,first_name = first_name).first()
        if student is None:
            student = Student(roll_no = roll_no,first_name = first_name,last_name = last_name)
            db.session.add(student)
            db.session.commit()
            return student,201
        else:
            raise FoundError(status_code=409)

    @marshal_with(student_fields)
    def put(self,student_id):
        student  =  Student.query.filter_by(student_id = student_id).first()
        if student is None:
            raise FoundError(status_code=400)
        args = student_parse.parse_args()
        roll_no = args.get("roll_no",None)
        first_name = args.get("first_name",None)
        last_name = args.get("last_name",None)
        if roll_no is None:
            raise NotGivenError(status_code=400,error_code="STUDENT001",error_message="Roll no is required")
        elif first_name is None:
            raise NotGivenError(status_code=400,error_code="STUDENT002",error_message="First name is required")
        else:
            student.roll_no = roll_no
            student.first_name = first_name
            student.last_name = last_name
            db.session.add(student)
            db.session.commit()
            return student
    
    @marshal_with(student_fields)
    def delete(self,student_id):
        student = Student.query.filter_by(student_id = student_id).scalar()
        if student is None:
            raise FoundError(status_code=404)
        db.session.delete(student)
        db.session.commit()
        return "",200
    

class EnrollmentAPI(Resource):
    def get(self,student_id):
        student = Student.query.filter_by(student_id = student_id).first()
        if student is None:
            raise NotGivenError(status_code=400,error_code="ENROLLMENT002",error_message="Student does not exist")
        enrollments = Enrollment.query.filter_by(student_id = student_id).all()
        if enrollments:
            enrolls = []
            for enrollment in enrollments:
                enrolls.append({"enrollment_id": enrollment.enrollment_id,"course_id":enrollment.course_id,"student_id":enrollment.student_id})
            return enrolls
        else:
            raise FoundError(status_code=404)


    def post(self,student_id):
        student = Student.query.filter_by(student_id = student_id).first()
        if student:
            args = enrollment_parse.parse_args()
            course_id = args.get("course_id",None)
            course = Course.query.filter_by(course_id = course_id).first()
            if course:
                enrollment = Enrollment(student_id = student_id,course_id = course_id)
                db.session.add(enrollment)
                db.session.commit()
                return enrollment,201
            else:
                raise NotGivenError(status_code=400,error_code="ENROLLMENT001",error_message="Course does not exist")
        else:
            raise FoundError(status_code=404)
        
    def delete(self,student_id,course_id):
        course = Course.query.filter_by(course_id = course_id).first()
        if course is None:
            raise NotGivenError(status_code=400,error_code="ENROLLMENT001",error_message="Course does not exist")
        student = Student.query.filter_by(student_id = student_id).first()
        if student is None:
            raise NotGivenError(status_code=400,error_code="ENROLLMENT002",error_message="Student does not exist")
        enrollment = Enrollment.query.filter_by(student_id = student_id,course_id = course_id).first()
        if enrollment:
            for enrollment in enrollment:
                if enrollment.course_id == course_id:
                    db.session.delete(enrollment)
            db.session.commit()
                    
        else:
            raise FoundError(status_code=404)
        


       
# addding resourses
api.add_resource(CourseAPI,"/api/course/<int:course_id>","/api/course")
api.add_resource(StudentAPI,"/api/student/<int:student_id>","/api/student")
api.add_resource(EnrollmentAPI,"/api/student/<int:student_id>/enrollment","/api/enrollment")


if __name__ == "__main__":
    app.run(debug = True,port = 500)