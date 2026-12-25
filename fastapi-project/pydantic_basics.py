'''PYDANTIC FUNDAMENTALS
INSTALLATION - pip install pydantic

Uses of Pydantic in FastAPI
Pydantic defines what data your API expects and checks whether incoming data follows those rules.
- Data validation: Rejects invalid values, such as marks above 100.
- Type conversion: Converts compatible values, such as "20" to 20.
- Request bodies: Defines the fields a client must send.
- Default values: Supplies a value when the client omits a field.
- Response models: Controls which fields the API returns.
- JSON conversion: Converts model data into a JSON string.
- Swagger documentation: Shows the expected request structure in /docs.



'''

from pydantic import BaseModel ,Field ,EmailStr ,field_validator , computed_field

# class Student(BaseModel):
#     name: str
#     age: int
#     course: str
#     marks: float

# student = Student(
#     name="Aman",
#     age=20,
#     course="CSE",
#     marks=85.5
# )

# print(student.name)
# print(student.marks)


'''  
FIELD()
  
Field() adds validation rules, default values, and descriptions to a model fields


Constraint	Meaning
gt-	Greater than
ge-	Greater than or equal to
lt-	Less than
le-	Less than or equal to
min_length-	Minimum length
max_length-	Maximum length
pattern - Must match a regular expression
'''

# class studentinfo(BaseModel):
#     name    :str = Field(...,min_length=2,max_length=50) # ... --> required | minimum 2 string character 
#     age     :int =Field(...,gt=0, lt=100)                # 1 to 99
#     marks   :int =Field(...,gt=0, le=100)                # 0 to 100
#     course  :str ="python"                             #default value=python
#     phone   :str |None=None                              #optional field can be empty

# s =studentinfo(name="vishal",age=23,marks=67 ,course="python")
# print(s.name,s.age,s.course,s.marks,s.phone)



'''
 step 4 -- EMAILSTR
 checks the text really looks like an email.
'''

class emailstudent(BaseModel):
    name : str
    email : EmailStr

s=emailstudent(
    name ="aman",
    email= "vishalkumaarr@gmail.com"
)

print(s.name, s.email)
'''STEP -5 @FIELD-VALIDATOR'''
'''@COMPUTED FIELD-> a value pydantic calculates for  us.'''

# @field_validator : our own custom rule
#Field Validator: In Pydantic, a field validator is used to check or modify the value of a specific field in a model. It runs during validation, before the model is created.

class student(BaseModel):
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
       


s =student(id="S001",
           name="vishal kumar",
           age=20,
           course="python",
           marks=99,
           email="vishalkuamrrr@gmail.com"

        )

# print(s.id)
# print(s.name)
# print(s.age)
# print(s.course)
# print(s.email)
# print(s.grade)

"""STEP -6 MODEL_DUMP()
TURNS A MADEL BACK INTO PYTHON DICTIONARY (SO THAT WE CAN SAVE IT LATER)

class gets converted into dictionary
"""

data = s.model_dump()
# print(data)



"""STEP 7 - CHECK OUR REAL DATA (STUDENTS.JSON)
every student in our file will go througgh the student model"""


import json

with open ("students.json","r") as file :
    raw =json.load(file)

"""UNPACKING OF JSON DATA=unpacks each students data into the Student model. """

for student_id , info in raw.items():
    s=student( **info)
    print(s.id ,s.name,s.email,s.age,s.course,s.marks,s.grade)


# run this in terminal for output
'''  cd .\fastapi-project
python .\pydantic_basics.py  '''
"""OUTPUT--S101 Vishal Vishalkumar@gmail.com 24 Python 94 A+
S102 Rahul rahulkumar@gmail.com 21 Web development 79 B
S103 Aman amankumar@gmail.com 20 Data science 89 A
S104 Pawan pawankumar@gmail.com 26 Data science 89 A
S105 Nayan nayanraj@gmail.com 23 Ai 98 A+"""



""" PYDANTIC FUNDAMENTAL COMPLETED"""