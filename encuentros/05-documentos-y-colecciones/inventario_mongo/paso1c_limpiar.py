"""Borra la colección de práctica de los pasos 1a y 1b."""
from conexion import get_db

get_db().practice.drop()
print("colección practice borrada")
