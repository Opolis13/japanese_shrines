from flask import Flask, render_template, request, redirect, url_for, json
from flask_mysqldb import MySQL
from flask import request
import os
import datetime

app = Flask(__name__)

mysql = MySQL(app)


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Shrines page
@app.route("/shrines", methods=["GET"])
def shrines():
    base_query = """
SELECT
    sh.shrine_id,
    sh.name,
    sh.founding_year,
    sh.prefecture_id,
    p.name as prefecture_name
FROM Shrines as sh
LEFT JOIN Prefectures as p ON sh.prefecture_id = p.prefecture_id
"""
    conditions = []
    params = {}

    name_filter = request.args.get("name", "").strip()
    year_filter = request.args.get("year", "").strip()
    prefecture_filter = request.args.get("prefecture", "").strip()

    if name_filter:
        conditions.append("sh.name LIKE %(name)s")
        params["name"] = f"%{name_filter}%"

    if year_filter:
        conditions.append("sh.founding_year = %(year)s")
        params["year"] = year_filter

    if prefecture_filter:
        conditions.append("p.name LIKE %(prefecture)s")
        params["prefecture"] = f"%{prefecture_filter}%"

    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)

    base_query += " ORDER BY sh.shrine_id;"

    cur = mysql.connection.cursor()
    cur.execute(base_query, params)
    shrines = cur.fetchall()
    cur.close()

    return render_template("shrines.html", shrines=shrines)


# Add new shrine
@app.route("/shrines/new", methods=["GET", "POST"])
def new_shrine():
    if request.method == "POST":
        name = request.form.get("name")
        year = request.form.get("year")
        prefecture_id = (
            request.form.get("prefecture_id")
            if request.form.get("prefecture_id")
            else None
        )

        shrine_query = """
        INSERT INTO Shrines (
            name, 
            founding_year, 
            prefecture_id
        ) VALUES (
            %(name)s, 
            %(year)s, 
            %(prefecture_id)s
        );
        """
        shrine_params = {
            "name": name,
            "year": year,
            "prefecture_id": prefecture_id,
        }

        cur = mysql.connection.cursor()
        cur.execute(shrine_query, shrine_params)
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("shrines"))

    prefectures_query = """
    SELECT 
        prefecture_id, 
        name 
    FROM Prefectures;
    """
    cur = mysql.connection.cursor()
    cur.execute(prefectures_query)
    prefectures = cur.fetchall()
    cur.close()

    return render_template("new_shrine.html", prefectures=prefectures)


# edit shrine data
@app.route("/shrines/<int:id>/edit", methods=["GET", "POST"])
def edit_shrine(id):
    cur = mysql.connection.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        founding_year = request.form.get("founding_year")
        prefecture_id = (
            request.form.get("prefecture_id")
            if request.form.get("prefecture_id")
            else None
        )
        update_shrine_query = """
        UPDATE Shrines
        SET name = %(name)s,
            founding_year = %(founding_year)s,
            prefecture_id = %(prefecture_id)s
        WHERE shrine_id = %(id)s
        ;
        """
        cur.execute(
            update_shrine_query,
            {
                "name": name,
                "founding_year": founding_year,
                "prefecture_id": prefecture_id,
                "id": id,
            },
        )

        mysql.connection.commit()
        cur.close()
        return redirect(url_for("shrines"))

    shrine_query = """
    SELECT
        shrine_id,
        name,
        founding_year,
        prefecture_id
    FROM Shrines
    WHERE shrine_id = %(id)s
    ;
    """
    cur.execute(shrine_query, {"id": id})
    shrine = cur.fetchone()

    prefectures_query = """
    SELECT
        prefecture_id,
        name
    FROM Prefectures
    ORDER BY name
    ;
    """
    cur.execute(prefectures_query)
    prefectures = cur.fetchall()

    cur.close()
    return render_template("edit_shrine.html", shrine=shrine, prefectures=prefectures)


# Delete shrine data
@app.route("/shrines/<int:id>/delete", methods=["POST"])
def delete_shrine(id):
    cur = mysql.connection.cursor()

    delete_shrine_query = """
    DELETE FROM Shrines
    WHERE shrine_id = %(id)s;
    """
    cur.execute(delete_shrine_query, {"id": id})
    mysql.connection.commit()
    cur.close()

    return redirect(url_for("shrines", success=f"Shrine {id} deleted successfully."))


# Spirits page
@app.route("/spirits")
def spirits():
    base_query = """
SELECT
    s.spirit_id
    , s.name
    , s.description
    , s.type
    , s.popularity
    , GROUP_CONCAT(sh.name ORDER BY sh.name) as shrine_names
FROM Spirits as s
LEFT JOIN Spirits_shrines as ss ON s.spirit_id = ss.spirit_id
LEFT JOIN Shrines as sh ON ss.shrine_id = sh.shrine_id
"""
    conditions = []
    params = {}

    name_filter = request.args.get("name", "").strip()
    type_filter = request.args.get("type", "").strip()

    if name_filter:
        conditions.append("s.name LIKE %(name)s")
        params["name"] = f"%{name_filter}%"

    if type_filter:
        conditions.append("s.type LIKE %(type)s")
        params["type"] = f"%{type_filter}%"

    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)

    base_query += """
GROUP BY
    s.spirit_id,
    s.name,
    s.description,
    s.type,
    s.popularity
;
"""

    cur = mysql.connection.cursor()
    cur.execute(base_query, params)
    spirits = cur.fetchall()
    cur.close()

    return render_template("spirits.html", spirits=spirits)


# Add new spirit
@app.route("/spirits/new", methods=["GET", "POST"])
def new_spirit():
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        type_ = request.form.get("type")
        popularity = request.form.get("popularity")
        shrines = request.form.getlist("shrine")
        spirit_query = """
INSERT INTO Spirits (
  name
  , description
  , type
  , popularity
) VALUES (
  %(name)s
  , %(description)s
  , %(type)s
  , %(popularity)s
)
;
"""
        spirit_params = {
            "name": name,
            "description": description,
            "type": type_,
            "popularity": popularity,
        }

        cur = mysql.connection.cursor()
        cur.execute(spirit_query, spirit_params)
        mysql.connection.commit()

        if shrines:
            spirit_id = cur.lastrowid
            shrine_query = """
INSERT INTO Spirits_shrines (
  spirit_id
  , shrine_id
) VALUES (
  %s
  , %s
)
;
"""
            shrines_values = [(spirit_id, int(shrine_id))
                              for shrine_id in shrines]
            cur.executemany(shrine_query, shrines_values)
            mysql.connection.commit()
        cur.close()
        return redirect(url_for("spirits"))
    shrines_query = """
SELECT
    shrine_id
    , name
FROM Shrines
;
"""
    cur = mysql.connection.cursor()
    cur.execute(shrines_query)
    shrines = cur.fetchall()
    return render_template("new_spirit.html", shrines=shrines)


# Edit spirit
@app.route("/spirits/<int:id>/edit", methods=["GET", "POST"])
def edit_spirit(id):
    cur = mysql.connection.cursor()

    if request.method == "POST":
        # method to update the spirit's details
        name = request.form.get("name")
        description = request.form.get("description")
        type_ = request.form.get("type")
        popularity = request.form.get("popularity")
        shrine_ids = request.form.getlist("shrine")

        # sql query to update the main data of the spirit?
        update_spirit_query = """
        UPDATE Spirits
        SET name = %(name)s,
            description = %(description)s,
            type = %(type)s,
            popularity = %(popularity)s
        WHERE spirit_id = %(id)s
        ;
        """

        cur.execute(
            update_spirit_query,
            {
                "name": name,
                "description": description,
                "type": type_,
                "popularity": popularity,
                "id": id,
            },
        )

        # so for updating the shrine associations we gotta delete old associations
        delete_shrines_query = """
        DELETE FROM Spirits_shrines
        WHERE spirit_id = %(id)s
        ;
        """
        cur.execute(delete_shrines_query, {"id": id})
        # put new shrine associations
        if shrine_ids:
            insert_shrines_query = """
            INSERT INTO Spirits_shrines (spirit_id, shrine_id)
            VALUES (%s, %s)
            ;
            """
            shrine_values = [(id, int(shrine_id)) for shrine_id in shrine_ids]
            cur.executemany(insert_shrines_query, shrine_values)

        mysql.connection.commit()
        cur.close()
        return redirect(url_for("spirits"))
    # get the current data
    spirit_query = """
    SELECT
        s.spirit_id,
        s.name,
        s.description,
        s.type,
        s.popularity,
        GROUP_CONCAT(ss.shrine_id) as shrine_ids
    FROM Spirits as s
    LEFT JOIN Spirits_shrines as ss ON s.spirit_id = ss.spirit_id
    LEFT JOIN Shrines as sh ON ss.shrine_id = sh.shrine_id
    WHERE s.spirit_id = %(id)s
    GROUP BY s.spirit_id
    ;
    """
    cur.execute(spirit_query, {"id": id})
    spirit = cur.fetchone()
    spirit["shrine_ids"] = (
        [int(id) for id in spirit["shrine_ids"].split(",")]
        if spirit["shrine_ids"]
        else []
    )
    shrines_query = """
SELECT
    shrine_id
    , name
FROM Shrines
;
"""
    cur.execute(shrines_query)
    shrines = cur.fetchall()
    cur.close()
    return render_template("edit_spirit.html", spirit=spirit, shrines=shrines)


# delete spirit
@app.route("/spirits/<int:id>/delete", methods=["POST"])
def delete_spirit(id):
    cur = mysql.connection.cursor()
    delete_spirit_query = """
    DELETE FROM Spirits
    WHERE spirit_id = %(id)s
    ;
    """
    cur.execute(delete_spirit_query, {"id": id})
    mysql.connection.commit()
    cur.close()

    return redirect(url_for("spirits"))


# Myths page
@app.route("/myths", methods=["GET"])
def myths():
    base_query = """
        SELECT
            m.myth_id,
            m.name,
            m.description,
            GROUP_CONCAT(s.name ORDER BY s.name SEPARATOR ', ') AS spirits_names
        FROM Myths as m
        LEFT JOIN Spirits_myths as sm on m.myth_id = sm.myth_id
        LEFT JOIN Spirits as s ON sm.spirit_id = s.spirit_id
    """

    conditions = []
    params = {}

    name_filter = request.args.get("name", "").strip()

    if name_filter:
        conditions.append("m.name LIKE %(name)s")
        params["name"] = f"%{name_filter}%"

    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)

    base_query += """
    GROUP BY
        m.myth_id,
        m.name,
        m.description
        ;
    """
    cur = mysql.connection.cursor()
    if params:
        cur.execute(base_query, params)
    else:
        cur.execute(base_query)
    myths = cur.fetchall()
    cur.close()

    for myth in myths:
        if myth["spirits_names"]:
            myth["spirits_names"] = [
                sname for sname in myth["spirits_names"].split(",") if sname.strip()
            ]
        else:
            myth["spirits_names"] = []

    return render_template("myths.html", myths=myths)


@app.route("/myths/new", methods=["GET", "POST"])
def new_myth():
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        spirit_ids = request.form.getlist("spirit_ids")

        myth_query = """
        INSERT INTO Myths (
        name,
        description)
        VALUES (%(name)s, %(description)s)
        ;
        """

        myth_params = {
            "name": name,
            "description": description,
        }

        cur = mysql.connection.cursor()
        cur.execute(myth_query, myth_params)
        mysql.connection.commit()

        myth_id = cur.lastrowid

        if spirit_ids:
            myth_spirits_values = [
                (myth_id, int(spirit_id)) for spirit_id in spirit_ids
            ]
            myth_spirits_query = """
            INSERT INTO Spirits_myths(
            myth_id, spirit_id)
            VALUES (%s, %s)
            ;
            """
            cur.executemany(myth_spirits_query, myth_spirits_values)
            mysql.connection.commit()

        cur.close()
        return redirect(url_for("myths"))

    spirits_query = """
    SELECT spirit_id, name
    FROM Spirits
    ;
    """
    cur = mysql.connection.cursor()
    cur.execute(spirits_query)
    spirits = cur.fetchall()
    cur.close()
    return render_template("new_myth.html", spirits=spirits)


# Edit myth
@app.route("/myths/<int:id>/edit", methods=["GET", "POST"])
def edit_myth(id):
    cur = mysql.connection.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        spirit_ids = request.form.getlist("spirit_ids")
        update_myth_query = """
        UPDATE Myths
        SET name = %(name)s, description = %(description)s
        WHERE myth_id = %(myth_id)s
        ;
        """
        cur.execute(
            update_myth_query, {"name": name,
                                "description": description, "myth_id": id}
        )

        delete_associations_query = """
        DELETE FROM 
        Spirits_myths 
        WHERE myth_id = %(myth_id)s;
        """

        cur.execute(delete_associations_query, {"myth_id": id})

        if spirit_ids:
            insert_associations_query = """
            INSERT INTO Spirits_myths (myth_id, spirit_id)
            VALUES (%s, %s)
            ;
            """
            association_values = [(id, int(spirit_id))
                                  for spirit_id in spirit_ids]
            cur.executemany(insert_associations_query, association_values)

        mysql.connection.commit()
        cur.close()
        return redirect(url_for("myths"))

    myth_query = """
    SELECT
        m.myth_id,
        m.name,
        m.description,
        GROUP_CONCAT(sm.spirit_id ORDER BY sm.spirit_id) as spirits_ids
    FROM Myths as m
    LEFT JOIN Spirits_myths as sm ON m.myth_id = sm.myth_id
    WHERE m.myth_id = %(id)s
    GROUP BY m.myth_id, m.name, m.description
    """
    cur.execute(myth_query, {"id": id})
    myth = cur.fetchone()
    myth["spirits_ids"] = (
        [int(sid) for sid in myth["spirits_ids"].split(",")]
        if myth["spirits_ids"]
        else []
    )

    spirits_query = """
    SELECT spirit_id, name
    FROM Spirits
    ;
    """
    cur.execute(spirits_query)
    spirits = cur.fetchall()
    cur.close()

    return render_template("edit_myth.html", myth=myth, spirits=spirits)


# Delete myth
@app.route("/myths/<int:id>/delete", methods=["POST"])
def delete_myth(id):
    cur = mysql.connection.cursor()
    delete_myth_query = """
    DELETE FROM Myths WHERE myth_id = %(id)s
    ;
    """
    cur.execute(delete_myth_query, {"id": id})

    delete_associations_query = """
    DELETE FROM Spirits_myths WHERE myth_id = %(id)s
    ;
    """
    cur.execute(delete_associations_query, {"id": id})

    mysql.connection.commit()
    cur.close()

    return redirect(url_for("myths"))


# Festivals page
@app.route("/festivals")
def festivals():
    base_query = """
SELECT
  f.festival_id
  , f.name
  , f.description
  , f.start_date
  , f.end_date
  , s.name as shrine_name
  , (SELECT GROUP_CONCAT(m.name ORDER BY m.name)
   FROM Festivals_myths AS fm
   LEFT JOIN Myths as m ON fm.myth_id = m.myth_id
   WHERE fm.festival_id = f.festival_id) AS myth_names
  , (SELECT GROUP_CONCAT(s.name ORDER BY s.name)
   FROM Festivals_spirits AS fs
   LEFT JOIN Spirits as s ON fs.spirit_id = s.spirit_id
   WHERE fs.festival_id = f.festival_id) AS spirit_names
FROM Festivals AS f
LEFT JOIN Shrines as s ON f.shrine_id = s.shrine_id
"""
    conditions = []
    params = {}

    name_filter = request.args.get("name", "").strip()
    month_filter = request.args.get("month", "").strip()

    if name_filter:
        conditions.append("f.name LIKE %(name)s")
        params["name"] = f"%{name_filter}%"
    if month_filter:
        start_date = datetime.datetime.strptime(month_filter, "%Y-%m").date()
        end_date = (start_date.replace(day=1) + datetime.timedelta(days=31)).replace(
            day=1
        ) - datetime.timedelta(days=1)
        conditions.append("f.start_date <= %(end_date)s")
        conditions.append("f.end_date >= %(start_date)s")
        params["start_date"] = f"{start_date}"
        params["end_date"] = f"{end_date}"

    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)
    base_query += """
;
"""
    cur = mysql.connection.cursor()
    cur.execute(base_query, params)
    festivals = cur.fetchall()
    cur.close()

    return render_template("festivals.html", festivals=festivals)


# Add new festival
@app.route("/festivals/new", methods=["GET", "POST"])
def new_festival():
    if request.method == "POST":
        name = request.form["name"]
        description = request.form["description"]
        start_date = request.form["start_date"]
        end_date = request.form["end_date"]
        shrine_id = request.form["shrine"]
        myth_ids = request.form.getlist("myth")
        spirit_ids = request.form.getlist("spirit")
        create_festival_query = """
INSERT INTO Festivals (
  name
  , description
  , start_date
  , end_date
  , shrine_id
) VALUES (
  %(name)s
  , %(description)s
  , %(start_date)s
  , %(end_date)s
  , %(shrine_id)s
)
;
"""
        festival_params = {
            "name": name,
            "description": description,
            "start_date": start_date,
            "end_date": end_date,
            "shrine_id": shrine_id,
        }
        cur = mysql.connection.cursor()
        cur.execute(create_festival_query, festival_params)
        mysql.connection.commit()

        festival_id = cur.lastrowid
        if myth_ids:
            create_myths_query = """
INSERT INTO Festivals_myths (
  festival_id
  , myth_id
) VALUES (
  %s
  , %s
)
;
"""
            myths_values = [(festival_id, int(myth_id))
                            for myth_id in myth_ids]
            cur.executemany(create_myths_query, myths_values)
            mysql.connection.commit()
        if spirit_ids:
            create_spirits_query = """
INSERT INTO Festivals_spirits (
  festival_id
  , spirit_id
) VALUES (
  %s
  , %s
)
;
"""
            spirits_values = [(festival_id, int(spirit_id))
                              for spirit_id in spirit_ids]
            cur.executemany(create_spirits_query, spirits_values)
            mysql.connection.commit()
        cur.close()
        return redirect(url_for("festivals"))
    shrines_query = """
SELECT
    shrine_id
    , name
FROM Shrines
;
"""
    myths_query = """
SELECT
    myth_id
    , name
FROM Myths
;
"""
    spirits_query = """
SELECT
    spirit_id
    , name
FROM Spirits
;
"""
    cur = mysql.connection.cursor()
    cur.execute(shrines_query)
    shrines = cur.fetchall()
    cur.execute(myths_query)
    myths = cur.fetchall()
    cur.execute(spirits_query)
    spirits = cur.fetchall()
    cur.close()

    return render_template(
        "new_festival.html", shrines=shrines, myths=myths, spirits=spirits
    )


# Edit festival
@app.route("/festivals/<int:festival_id>/edit", methods=["GET", "POST"])
def edit_festival(festival_id):
    cur = mysql.connection.cursor()
    if request.method == "POST":
        myth_ids = request.form.getlist("myth")
        spirit_ids = request.form.getlist("spirit")
        params = {
            "festival_id": festival_id,
            "name": request.form["name"],
            "description": request.form["description"],
            "start_date": request.form["start_date"],
            "end_date": request.form["end_date"],
            "shrine_id": request.form["shrine"],
            "myth_ids": myth_ids,
            "spirit_ids": spirit_ids,
        }

        # update festival
        update_festival_query = """
UPDATE Festivals
SET
  name = %(name)s
  , description = %(description)s
  , start_date = %(start_date)s
  , end_date = %(end_date)s
  , shrine_id = %(shrine_id)s
WHERE festival_id = %(festival_id)s
;
"""
        cur.execute(update_festival_query, params)
        mysql.connection.commit()

        # delete all M:N relations
        delete_myths_query = """
DELETE FROM Festivals_myths
WHERE festival_id = %(festival_id)s
"""
        delete_spirits_query = """
DELETE FROM Festivals_spirits
WHERE festival_id = %(festival_id)s
"""
        cur.execute(delete_myths_query, {"festival_id": festival_id})
        cur.execute(delete_spirits_query, {"festival_id": festival_id})
        mysql.connection.commit()

        # create all M:N relations
        create_myths_query = """
INSERT INTO Festivals_myths (
  festival_id
  , myth_id
) VALUES (
  %s
  , %s
)
;
"""
        myths_values = [(festival_id, int(myth_id)) for myth_id in myth_ids]
        cur.executemany(create_myths_query, myths_values)
        create_spirits_query = """
INSERT INTO Festivals_spirits (
  festival_id
  , spirit_id
) VALUES (
  %s
  , %s
)
;
"""
        spirits_values = [(festival_id, int(spirit_id))
                          for spirit_id in spirit_ids]
        cur.executemany(create_spirits_query, spirits_values)
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("festivals"))
    # get the current data
    festival_query = """
SELECT
  f.festival_id
  , f.name
  , f.description
  , f.start_date
  , f.end_date
  , f.shrine_id
  , (SELECT GROUP_CONCAT(fm.myth_id ORDER BY fm.myth_id)
   FROM Festivals_myths AS fm
   WHERE fm.festival_id = f.festival_id) AS myth_ids
  , (SELECT GROUP_CONCAT(fs.spirit_id ORDER BY fs.spirit_id)
   FROM Festivals_spirits AS fs
   WHERE fs.festival_id = f.festival_id) AS spirit_ids
FROM Festivals AS f
WHERE f.festival_id = %(festival_id)s
    """
    shrines_query = """
SELECT
    shrine_id
    , name
FROM Shrines
;
"""
    myths_query = """
SELECT
    myth_id
    , name
FROM Myths
;
"""
    spirits_query = """
SELECT
    spirit_id
    , name
FROM Spirits
;
"""
    cur.execute(festival_query, {"festival_id": festival_id})
    festival = cur.fetchone()
    cur.execute(shrines_query)
    shrines = cur.fetchall()
    cur.execute(myths_query)
    myths = cur.fetchall()
    cur.execute(spirits_query)
    spirits = cur.fetchall()
    cur.close()
    festival["myth_ids"] = (
        list(map(int, festival["myth_ids"].split(","))
             ) if festival["myth_ids"] else []
    )
    festival["spirit_ids"] = (
        list(map(int, festival["spirit_ids"].split(",")))
        if festival["spirit_ids"]
        else []
    )
    return render_template(
        "edit_festival.html",
        festival=festival,
        shrines=shrines,
        myths=myths,
        spirits=spirits,
    )


# Delete festival
@app.route("/festivals/<int:festival_id>/delete", methods=["POST"])
def delete_festival(festival_id):
    cur = mysql.connection.cursor()
    delete_festival_query = """
DELETE FROM Festivals
WHERE festival_id = %(festival_id)s
;
    """
    cur.execute(delete_festival_query, {"festival_id": festival_id})
    mysql.connection.commit()
    cur.close()
    return redirect(url_for("festivals"))


# Prefectures page
@app.route("/prefectures")
def prefectures():
    name_filter = request.args.get("name", "").strip()

    base_query = """
    SELECT
        p.prefecture_id,
        p.name
    FROM Prefectures as p
    """
    params = {}
    if name_filter:
        base_query += " WHERE name LIKE %(name)s"
        params["name"] = f"%{name_filter}%"

    base_query += " ORDER BY p.prefecture_id;"

    cur = mysql.connection.cursor()
    cur.execute(base_query, params)
    prefectures = cur.fetchall()
    cur.close()

    return render_template("prefectures.html", prefectures=prefectures)


# Add new prefecture
@app.route("/prefectures/new", methods=["GET", "POST"])
def new_prefecture():
    if request.method == "POST":
        name = request.form.get("name").strip()

        prefecture_query = """
        INSERT INTO Prefectures (name)
        VALUES (%(name)s);
        """
        prefecture_params = {"name": name}

        cur = mysql.connection.cursor()
        cur.execute(prefecture_query, prefecture_params)
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("prefectures"))

    return render_template("new_prefecture.html")


# Edit prefecture
@app.route("/prefectures/<int:prefecture_id>/edit", methods=["GET", "POST"])
def edit_prefecture(prefecture_id):
    cur = mysql.connection.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        update_prefecture_query = """
        UPDATE Prefectures
        SET name = %(name)s
        WHERE prefecture_id = %(prefecture_id)s
        ;
        """
        cur.execute(
            update_prefecture_query,
            {"name": name, "prefecture_id": prefecture_id},
        )
        mysql.connection.commit()
        cur.close()
        return redirect(url_for("prefectures"))

    prefecture_query = """
    SELECT
        p.prefecture_id,
        p.name
    FROM Prefectures as p
    WHERE prefecture_id = %(prefecture_id)s
    ;
    """
    cur.execute(prefecture_query, {"prefecture_id": prefecture_id})
    prefecture = cur.fetchone()
    cur.close()

    return render_template("edit_prefecture.html", prefecture=prefecture)


# Delete prefecture
@app.route("/prefectures/<int:prefecture_id>/delete", methods=["POST"])
def delete_prefecture(prefecture_id):
    cur = mysql.connection.cursor()

    delete_prefecture_query = """
    DELETE FROM Prefectures
    WHERE prefecture_id = %(prefecture_id)s
    ;
    """

    cur.execute(delete_prefecture_query, {"prefecture_id": prefecture_id})
    mysql.connection.commit()
    cur.close()

    return redirect(url_for("prefectures"))


if __name__ == "__main__":
    app.run(port=3837, debug=True)
