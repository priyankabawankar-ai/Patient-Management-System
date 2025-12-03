from fastapi import FastAPI,Path,HTTPException,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
import json


def load_data():
        with open('patients.json','r') as f:
            data=json.load(f)
        return data

def save_data(data):
       with open('patients.json','w') as f:
              json.dump(data,f)


class Patient(BaseModel):
       
       id:Annotated[str,Field(...,description='ID of the Patient',examples=['P001'])]
       name:Annotated[str,Field(...,description='Name of the Patient')]
       city:Annotated[str,Field(...,description='City where the patient is living')]
       age:Annotated[int,Field(...,gt=0,lt=120,description='Age of the Patient')]
       gender:Annotated[Literal['male','female','other'],Field(...,description='Gender of the patient')]
                                                               
       height:Annotated[float,Field(...,gt=0,description='Height of the patient in meter')]
       weight:Annotated[float,Field(...,gt=0,description='Weight of the patient in kgs')]

@computed_field
@property
def bmi(self)-> float:
       bmi=round(self.weight/(self.height**2),2)
       return bmi

@computed_field
@property
def verdict(self)->str:
       if self.bmi<18.5:
              return 'Underweight'
       elif self.bmi<25:
              return 'Normal'
       elif self.bmi<30:
              return 'Overweight'
       else:
              return 'Obese'
       
class PatientUpdate(BaseModel):
       
       name: Annotated [Optional [str], Field(default=None)]
       city: Annotated [Optional [str], Field (default=None)]
       age: Annotated [Optional [int], Field (default=None, gt=0)]
       gender: Annotated [Optional [Literal['male', 'female']], Field (default=None)]
       height: Annotated [Optional[float], Field (default=None, gt=0)]
       weight: Annotated [Optional [float], Field(default=None, gt=0)]
       
       
       
       
app=FastAPI()

@app.get("/")

def hello():
    return {'message':"Patient Management System API"}

@app.get('/about')

def about():
            return {'message':'Fully functional API to manage your patients record'}


@app.get('/view')

def view():
      data= load_data()
      return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id:str= Path(...,description='ID of the patient in DB',example='P001')):
       data=load_data()

       if patient_id in data:
              return data[patient_id]
       raise HTTPException(status_code=404,detail='Patient Not Found')

@app.get('/sort')
def sort_patients(sort_by:str =Query(...,description='sort on the basis of height,weight or bmi'),order:str =Query('asc',description='sort in asc or desc order')):
       valid_fields=['height','weight','bmi']
       if sort_by not in valid_fields:
              raise HTTPException(status_code=400,detail=f'Invalid field select from {valid_fields}')
       
       if order not in ['asc','desc']:
              raise HTTPException(status_code=400,detail='Invalid order select between asc and desc')
       data=load_data()

       sort_order=True if order=='desc' else False
       sorted_data=sorted(data.values(),key=lambda x:x.get(sort_by,0),reverse=sort_order)

       return sorted_data

@app.post('/create')
def create_patient(patient:Patient):
       #load the existing data
      data= load_data()

      #Check if patient already exist

      if patient.id in data:
             raise HTTPException(status_code=400,detail='Patient Already exist')
      # Add new patient to the database

      data[patient.id]=patient.model_dump(exclude='id')

      # Save the data in json file

      save_data(data)

      return JSONResponse(status_code=201,content={'message':'Patient created successfully'})

@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate):
    data = load_data()

    # Check if patient exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient Not Found')
    
    existing_patient_info = data[patient_id]

    # Extract only fields provided by user
    updated_fields = patient_update.model_dump(exclude_unset=True)

    # Update fields one by one
    for key, value in updated_fields.items():
        existing_patient_info[key] = value

    # Restore ID
    existing_patient_info['id'] = patient_id

    # Validate updated data against Patient model
    patient_pydantic_obj = Patient(**existing_patient_info)

    # Remove id before saving (if your storage excludes id)
    saved_data = patient_pydantic_obj.model_dump(exclude={'id'})

    # Save back to storage
    data[patient_id] = saved_data
    save_data(data)

    return JSONResponse(
        status_code=200,
        content={'message': 'Patient Updated Successfully'}
    )


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id):
       data=load_data()
       if patient_id not in data:
              raise HTTPException(status_code=404,detail='Patient Not Found')
       
       del data[patient_id]
       save_data(data)
       return JSONResponse(status_code=200,content={'message':'Patient Deleted Successfully'})