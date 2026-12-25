
from fastapi import FastAPI ,HTTPException,Path ,Query
from pydantic import BaseModel, field_validator,Field,computed_field,EmailStr
import json
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

  #HTTP METHODS--GET is used to retrieve data from the server.


@app.get("/") # home page 
def home():
    return {"message": "Welcome to FastAPI"}



@app.get("/about") 
def about():
    return {"message": "This is About Page"}

@app.get("/hello")
def hello():
    return {"message": "This is Hello Page"}

# Function to read JSON data  /// 
# #helper function-1
def load_data():
    with open("students.json", "r") as file:
        return json.load(file)

#helper function-2 (that saves data in json file)

def save_data(data):
    with open("students.json","w") as file:
        json.dump(data,file,indent=4)  #indent=4 keeps the file readable  

@app.get("/student")
def student():
    return load_data()
#PATH PARAMETER

# student _id -> this is our path parameter.
#Path() to indicate that the path parameter is required.
#  ...  -->	Indicates that the parameter is required.
# description -->	Describes the parameter in Swagger documentation.
@app.get("/students/{student_id}")
def get_id(student_id: str = Path(..., description="The ID of the student", examples=["S001"])):
    
    data =load_data ()  # http://127.0.0.1:8000/students/S001      for PATH PARAMETER





#Exception Handling in FastAPI

    if student_id not in data:
        raise HTTPException(status_code=404,detail=f"student with id '{student_id}' not found")
    return data[student_id]

# PATH PARAMETER  
#URL->> http://127.0.0.1:8000/filter?course=Data%20science
#URL->> http://127.0.0.1:8000/filter?course=Web20%development
#URL->> http://127.0.0.1:8000/filter?course=Python


@app.get("/filter")
def filter_student(course:str =Query(None,
                                     description="show only students in this course",
                                     examples=["Python"])):
    
    data =load_data()


    if course is None:
        return data

    
    filtered={}
    for student_id , info in data.items():
        if info ["course"].lower()==course.lower():
            filtered[student_id]=info 

    return filtered    

# SORTING STUDENTS DATA ON THE BASIS OF [MARKS,AGE ,NAME] in different orders[ASC,DESC]


#url-> http://127.0.0.1:8000/sort?sort_by=marks&order=asc   

SORT_FIELDS=["marks","age","name"]
SORT_ORDER =["asc","desc"]

@app.get('/sort')
def sort_students(
    sort_by:str = Query(None,description="sort by marks,name,age", examples="marks"),
    order :str=Query(None,description="asc or desc",examples="asc")
):

    # If the given sort_by input doesn't belongs to any (MARKS,AGE ,NAME)we will raise an error .
    if sort_by not in SORT_FIELDS:
        raise HTTPException(status_code=404,
                            detail=f"Invalid sort_by '{sort_by}',choose from {SORT_FIELDS}"
                            )

 # If the given sort_by input doesn't belongs to any (ASC ,DESC)we will raise an error .
    if order not in SORT_ORDER:
             raise HTTPException(status_code=404,
                                 detail=f"Invalid order '{order}'.choose from {SORT_ORDER}"
                                 )
    data = load_data()

    # step_1 Turn a dictionary into a list, putting the Id inside each student
    students = []
    for student_id, info in data.items():
        student = info.copy()
        student["id"] = student_id
        students.append(student)

# step -2 sort the list by the choosen field
    reverse = (order == "desc") #order =asc ->reverse =False
    sorted_students = sorted(
        students,
        key=lambda student: student[sort_by],
        reverse=reverse
    )
    return sorted_students 


# PAGINATION 

#url -> http://127.0.0.1:8000/paginate?page=1&limit=2

@app.get("/paginate")
def paginate_student(
    page:int =Query(1,ge=1,description="which page you want (start from 1)"),
    limit:int=Query(2,ge=1, le=100,description="How many students on one page (1 to 100)")
    ):
    data = load_data()

# step_1 Turn a dictionary into a list, putting the Id inside each student
    students = []
    for student_id, info in data.items():
        student = info.copy()
        student['id'] = student_id
        students.append(student)

    start = (page - 1) * limit
    end = start + limit
    page_student = students[start:end]
    total_students = len(students)

    return {
        "page": page,
        "limit": limit,
        "total_students": total_students,
        "students": page_student
    }





"""REQUEST BODY -->A request body is the data a client sends to the server in an HTTP request. It commonly used with POST, PUT, and PATCH requests.


POST-->The POST method is used to send data to the server, usually to create a new record.

In the student API, student: Student tells FastAPI to read the request body and validate it using the Student model."""

""" THE CLASS student(Basemodel) is responsible for check valid data"""    
class Student(BaseModel):
    id :str =Field(..., examples=["S001"])
    name:str =Field(..., min_length=2,max_length=50)
    age :int=Field(...,gt=0,le=100)
    course : str=Field(...,max_length=50)
    marks : int=Field(...,ge=0, le=100)
    email : EmailStr

    # custom rule: Name must contain only letters and spaces
    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ","").isalpha():
            raise ValueError("Name must contain only letters and spaces")

        return value.title()

    # calculate grade of a student w.r.t marks
    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+" 
        elif self.marks >=80:
            return "A"
        elif self.marks >=70:
            return "B"
        elif self.marks >=60:
            return "C"
        else:
            return "Fail"

    
@app.post("/create", status_code=201)
def add_student(student: Student):
    data = load_data()

    if student.id in data:
        raise HTTPException(status_code=400,detail=f"student with id'{student.id}' is already exists ")
    data[student.id] = student.model_dump(exclude={ "grade"})
    save_data(data)

    return {"message": "Student created successfully", "student": student}


    """ PUT METHOD --used to update or replace an existing record on the server."""



class StudentUpdate(BaseModel):
   
    name:str |None =Field(None,min_length=2,max_length=100)
    age :int|None=Field(None,ge=1,le=100)
    course : str|None=Field(None,max_length=50)
    marks : int|None=Field(None,ge=0, le=100)
    email : EmailStr|None=None



@app.put("/update/{student_id}")
def update_student(
    student_update:StudentUpdate,
    student_id:str=Path(...,description="The id of the student",examples=["S001"])
):
    data=load_data()
    
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"student with id '{student_id}'not found"
        )


    #STEP-1 The student as it is right now .
    existing=data[student_id]



    # STEP 2: only the fields the client  actually sent

    update = student_update.model_dump(exclude_unset=True)


    #STEP 3--> copy the  new values on the top of old one.

    for key, value in update.items():
        existing[key] = value


    #STEP 4: check the final student again 

    student=Student( **existing)

    data[student_id]=student.model_dump(exclude=["id","grade"])
    save_data(data)


    return {"message": "student updated succesfully","student":student}



"""DELETE--->  DELETE method removes an existing record from the server."""


@app.delete("/delete/{student_id}")
def delete_student(
    student_id :str=Path(...,description="The Id of the student",examples=["S001"])
):
    data =load_data()

    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"student with id '{student_id}' not found"
        )

    del data[student_id]# S007
    save_data(data)


    return {"message": f"student'{student_id}'deleted succesfully"}
    
            

