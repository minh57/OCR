from readPdf import read_pdf
import pyodbc
data = read_pdf()

PartNo = data["PARTS NO."]["value"]
Rev = data["REV."]["value"]
NonFlambility = data["NONFLMBLTY"]["value"]
Material = data["MTRL INDIC."]["value"]
Manufacture = data["MANUFCTRER"]["value"]
Grade_TypeNo = data["GRADE/TP NO."]["value"]
ColorName = data["COLOR NAME"]["value"]
ColorNo = data["COLOR NO."]["value"]
RegrindingRate = data["Regrinding Rate"]["value"]
TypeOfGear = data["TypeOfGear"]["value"]
print(TypeOfGear)
ToothProfile = data["TOOTH PROFILE"]["value"]
RefPitchDia = data["REF, PITCH DIA."]["value"]
RootDia = ",".join(data["R. OF ROOT OF T."]["value"])
TcompDev = data["T-T COMP. DEV."]["value"]
TotalCompDev = data["TOTAL COMP. DEV."]["value"]

try:
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=cvn-veng;"
        "DATABASE=PartDb;"
        "UID=sa;"
        "PWD=tim@2020;"
    )
    cursor = conn.cursor()

    conn.execute("""
        Update MOSpecTest
        Set 
            LatestDWG = ?,
            NonFlambility = ?,
            Material = ?,
            Manufacture = ?,
            Grade_TypeNo = ?,
            ColorName = ?,
            ColorNo = ?,
            RegrindingRate = ?,
            TypeOfGear = ?,
            ToothProfile = ?,
            RefPitchDia = ?,
            RootDia = ?,
            TcompDev = ?,
            TotalCompDev = ?
        WHERE PartNo = ?
    """,Rev,NonFlambility,Material,Manufacture,Grade_TypeNo,ColorName,ColorNo,RegrindingRate,TypeOfGear,ToothProfile,RefPitchDia,RootDia,TcompDev,TotalCompDev,PartNo
    )
    conn.commit()
    conn.close()
    print("OK")

except Exception as e:
    print("❌ Connect failed!")
    print(e)

