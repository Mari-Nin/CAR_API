from flask import Flask,request,jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_FILE= "carbase.db"

def create_db():
    with sqlite3.connect(DB_FILE) as connection:
        cursor= connection.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS cars(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       name TEXT NOT NULL,
                       color TEXT NOT NULL,
                       mileage INTEGER NOT NULL,
                       year INTEGER NOT NULL)       """)
        connection.commit()
create_db()

@app.route("/cars",methods=["GET"])
def show_all():
    with sqlite3.connect(DB_FILE) as connection:
        connection.row_factory = sqlite3.Row
        cursor=connection.cursor()
        cursor.execute("SELECT * FROM cars")
        all_cars = cursor.fetchall()
    return jsonify([dict(car) for car in all_cars]),200
   
@app.route("/cars/<int:car_id>",methods = ["GET"])    
def get_one_car(car_id):
     with sqlite3.connect(DB_FILE) as connection:
          connection.row_factory = sqlite3.Row
          cursor = connection.cursor()
          cursor.execute("SELECT * FROM cars WHERE id =?",(car_id,))
          car = cursor.fetchone()
          if not car:
               return jsonify({"error": f"Car with car_id {car_id} does not exist"}),404
          return jsonify(dict(car)),200
@app.route("/cars",methods=["POST"])    
def add_cars():
         data=request.get_json()
         if not data:
              return jsonify({"error":"Invalid json"}),400
         added_car = None
         add_checker=None
         name = data.get("name")
         if name:
              name = name.title()
         color = data.get("color")
         mileage =data.get("mileage")
         year = data.get("year")
         if not all([name,color,mileage,year]):
              return jsonify({"error": "Enter all data"}),400
         try:
              mileage = int(mileage)
              year = int(year)
         except ValueError:
             return jsonify({"error": "Enter numbers"}), 400

         age = datetime.now().year-year 
         if age >6:
                    add_checker =  "This vehicle is not supported by Georgian law"
         elif age<0:
                    add_checker =  "You entered future year"
         elif mileage <1:
                    add_checker =  "Enter positive numbers"
         if add_checker:
               return jsonify({"error": add_checker}), 400
         
         with sqlite3.connect(DB_FILE)  as connection:
               connection.row_factory=sqlite3.Row
               cursor = connection.cursor()
               cursor.execute("""INSERT INTO cars (
                        name,color,mileage,year)
                        VALUES(?,?,?,?) """, (name,color,mileage,year))
               connection.commit()
               new_id = cursor.lastrowid
               cursor.execute("SELECT * FROM cars WHERE id=?", (new_id,))
               added_car=cursor.fetchone()
         return jsonify(dict(added_car)),201
@app.route("/cars/<int:car_id>", methods=["PUT"])
def update_car(car_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    name = data.get("name")
    color = data.get("color")
    mileage = data.get("mileage")
    year = data.get("year")
    if name:
         name = name.title()
    if not all([name, color, mileage, year]):
        return jsonify({"error": "Enter all data"}), 400

    try:
        mileage = int(mileage)
        year = int(year)
    except ValueError:
        return jsonify({"error": "Mileage and year must be numbers"}), 400

    age = datetime.now().year - year
    if age > 6:
        return jsonify({"error": "This vehicle is not supported by Georgian law"}), 400
    elif age < 0:
        return jsonify({"error": "You entered a future year"}), 400
    elif mileage < 1:
        return jsonify({"error": "Mileage must be positive"}), 400

    with sqlite3.connect(DB_FILE) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM cars WHERE id=?", (car_id,))
        old_car = cursor.fetchone()

        if old_car:
            cursor.execute("UPDATE cars SET name=?, color=?, mileage=?, year=? WHERE id=?",
            (name, color, mileage, year, car_id))

        else:
            cursor.execute("INSERT INTO cars (id, name, color, mileage, year) VALUES (?, ?, ?, ?, ?)",
                (car_id, name, color, mileage, year) )
  
        connection.commit()
        cursor.execute("SELECT * FROM cars WHERE id=?", (car_id,))
        updated_car = cursor.fetchone()

    return jsonify(dict(updated_car)), 200
         
        
@app.route("/cars/<int:car_id>",methods=["DELETE"])
def delete_car(car_id):
     with sqlite3.connect(DB_FILE) as connection:
          connection.row_factory = sqlite3.Row
          cursor = connection.cursor()
          cursor.execute("SELECT * FROM cars WHERE id=?", (car_id,))
          car = cursor.fetchone()
          if not car:
               return jsonify({"error": f"Car with ID {car_id} does not exist"}),404
          cursor.execute("DELETE FROM cars WHERE id=?",(car_id,))
          connection.commit()
     return jsonify({"message":f"Car number {car_id} is deleted"}),200



if __name__ =="__main__":
    app.run(debug=True)
    