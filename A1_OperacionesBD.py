import pandas as pd
from datetime import datetime

import numpy as np
import math
import re
import os

from sqlalchemy import create_engine, MetaData, Table, Column, PrimaryKeyConstraint, inspect
from sqlalchemy.ext.declarative import declarative_base

import pandas.io.sql as psql
import psycopg2
from psycopg2 import sql

from A2_OperacionesDF import fAsignaTipos

## Abrir y cerrar conexiones
def openConnection(miUser,miPass,miHost,miPort,miDB):
    print(datetime.now(), "Conexión a: "+ miHost)
    try:
        return psycopg2.connect(user=miUser,
                                password=miPass,
                                host=miHost,
                                port=miPort,
                                database=miDB)
    except psycopg2.Error as e:
        print("Ocurrió un error al conectar a PostgreSQL: ", e)
    return None

def closeConnection(conexion):
    try:
        if(conexion):
            conexion.close()
    except Exception as e:
        print(e)


## Conexión a Bases de Datos
def openSimo():
    return openConnection("jlmartinez","Leon2025*","chami8.cnsc.net","5432","simo")

def openWayu():
    return openConnection("jlmartinez","Leon2025*","192.168.50.82","5432","simo40")

def openSiep():
    return openConnection("jlmartinez","Leon2025*","chimila2.cnsc.net","5432","entidades")

def openChibcha():
    return openConnection("jlmartinez","Leon2025*","chibcha3.cnsc.net","5432","simo")

def openEdl(): #Tacana
    return openConnection("jlmartinez","Leon2025*","192.168.50.72","5432","stedel")

def openTariano():
    return openConnection("usrsimo","12345","tariano1.cnsc.net","5432","simo40")

def openCaribe():
    return openConnection("usrsimo","12345","caribe1.cnsc.net","5432","simo40")

def openCosteo():
    return openConnection("usrcosteo","Costeo123456*","caribe1.cnsc.net","5432","bdcosteo")

def openMDM():
    return openConnection("usradmmdm","1925Feb2025_x/","sikuane1.cnsc.net","5432","BDMDM")


## Engine de las BD
def fEngine(miUser,miPass,miHost,miPort,miDB):
    return create_engine('postgresql+psycopg2://'+miUser+':'+miPass+'@'+miHost+':'+miPort+'/'+miDB)

def engineWayu(): #Wayu
    return fEngine("jlmartinez","Leon2025*","192.168.50.82","5432","simo40")

def engineTariano():
    return fEngine("usrsimo","12345","tariano1.cnsc.net","5432","simo40")

def engineMDM():
    return fEngine("usradmmdm","1925Feb2025_x/","sikuane1.cnsc.net","5432","BDMDM")

## Función que retorna los resultados de una consulta
def fConsultaScript(conexion, query):
    dfS = None
    try:
        dfS = psql.read_sql(query, conexion)
        closeConnection(conexion)
        print(datetime.now(),"DF Query Consultado from ",re.search(r'\bFROM\s+(\w+)', query, re.IGNORECASE).group(1))
    except Exception as e:
        res = str(e)
    return dfS

## Función que retorna el dataframe de una tabla
def fConsultaTabla(conexion, esquema, tabla):
    query = "SELECT * FROM " + esquema + "." + tabla
    df = fConsultaScript(conexion, query)
    if isinstance(df, pd.DataFrame):
        for columna in ['created_date','last_modified_date','created_by_id','last_modified_by_id']:
            if columna in df.columns:
                df.drop(columna, axis=1, inplace=True)
    return df

## Crear Tabla
def fCrearTabla(miDF, miEngine, miEsquema, miTabla, td=None, boolPk=False):
    if isinstance(miDF, pd.DataFrame):
        print("\n", datetime.now(), f'Inicio Crear tabla {miEsquema}.{miTabla}', miDF.shape)
        if td is None:
            miDtypes = fAsignaTipos(miDF)
        else:
            miDtypes = fAsignaTipos(miDF,td)

#        fEliminarLlaves(miEngine, miEsquema, miTabla)
        metadata = MetaData(schema=miEsquema) #metadata = MetaData(bind=miEngine, schema=miEsquema)
        columnas = [Column(col_name, col_type) for col_name, col_type in miDtypes.items()]
        cTabla = Table(miTabla, metadata, *columnas, schema=miEsquema)

        if inspect(miEngine).has_table(miTabla, schema=miEsquema):
            cTabla.drop(miEngine)

        try:
            if boolPk:
                pk = PrimaryKeyConstraint('id', name=f"pk_{miTabla}")
                cTabla.append_constraint(pk)
                metadata.create_all(engineMDM())
            else:
                cTabla.create(miEngine, checkfirst=True)

            miDF.to_sql(miTabla, miEngine, schema=miEsquema, if_exists='append', index=False)
            
            if boolPk:
                script = f'SELECT max(id)+1 FROM {miEsquema}.{miTabla}'
                mx = fConsultaScript(openMDM(),script)
                script = f'ALTER SEQUENCE {miEsquema}.{miTabla}_id_seq RESTART {mx.iloc[0,0]}'
                fEjecutaScript(openMDM(),script)
            
            res = f'Tabla {miEsquema}.{miTabla} creada correctamente\n'
        except Exception as e:
            res = f'Excepción: {str(e)}\nTabla {miEsquema}.{miTabla} NO creada'
        metadata.clear()
    else:
        res = f'Tabla {miEsquema}.{miTabla} NO es un DataFrame'
    print(datetime.now(), res)


## LISTA (0-conexion, 1-esquema, 2-tabla, 3-medalla, 4-nuevaTabla)
def fCopiarTablas(lista, bCopiar=True):
    for item in lista:
        if bCopiar:
            dfTabla = fConsultaTabla(item[0], item[1], item[2])
            fCrearTabla(dfTabla, engineMDM(), item[3], item[4], None)
        else:
            closeConnection(item[0])


## Función que elimina todos los registros de una tabla de la BD
def fLimpiaTabla(conexion, esquema, tabla):
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM " + esquema + "." + tabla)
    conexion.commit()
    closeConnection(conexion)
    print(datetime.now(),"Eliminar registros de tabla "+ esquema + "." +tabla)


## Función que ingresa en una tabla de la BD
def fInsertaRegistros(conexion, esquema, tabla, df):
    cursor = conexion.cursor()
    cols = ",".join([str(i) for i in df.columns.tolist()])
    for i, row in df.iterrows():
        sql = "INSERT INTO " + esquema + "." + tabla + " (" +cols+ ") VALUES (" + "%s,"*(len(row)-1) + "%s)"
        #print(sql, tuple(row))
        cursor.execute(sql, tuple(row))
    conexion.commit()
    closeConnection(conexion)
    print(datetime.now(),"Datos insertados en tabla "+ esquema + "." +tabla)


# Función que ingresa los registros en la tabla de la BD
def fInsertaTabla(conexion, esquema, tabla, df):
    cursor = conexion.cursor()
    cols = ",".join([str(i) for i in df.columns.tolist()])
    placeholders = ",".join(["%s"] * len(df.columns))
    consulta_sql = sql.SQL(f"INSERT INTO {esquema}.{tabla} ({cols}) VALUES ({placeholders})")
    datos = [tuple(x) for x in df.to_records(index=False)]
    cursor.executemany(consulta_sql, datos)
    conexion.commit()
    cursor.close()
    print("Datos insertados por registros en tabla {}.{}".format(esquema, tabla))


## Función que ejecuta una acción de la BD
def fEjecutaScript(conexion,script):
    cursor = conexion.cursor()
    cursor.execute(script)
    conexion.commit()
    closeConnection(conexion)
    print(datetime.now(),"Ejecutar script")


def fEliminarLlaves(miEngine,miEsquema,miTabla):
    query = f"""
        select
        split_part(pg.conrelid::regclass::varchar,'.',1) esquema_origen,
        split_part(pg.conrelid::regclass::varchar,'.',2) tabla_origen,
        pg.conname,
        pg.contype,
        cc.table_schema,
        cc.table_name,
        cc.column_name,
        pg_get_constraintdef(oid) detalle
        FROM information_schema.constraint_column_usage cc
        join pg_constraint pg on (cc.constraint_name = pg.conname)
        where contype in ('f','p')
        and cc.table_schema = '{miEsquema}'
        and cc.table_name = '{miTabla}'
        order by contype """
    dfConst = fConsultaScript(openMDM(), query)

    for i, row in dfConst.iterrows():
        with miEngine.connect() as con:
            ejecuta = f"ALTER TABLE {row[0]}.{row[1]} DROP CONSTRAINT IF EXISTS {row[2]};"
            print(ejecuta)
            con.execute(ejecuta)


## Retorna consulta de una columna en una lista
def fRetornaLista(conexion,query):
    dfLista = fConsultaScript(conexion,query)
    print(dfLista.shape)
    ListaS = "'" + "','".join(dfLista.iloc[:, 0].astype(str)) + "'"
    return ListaS


## Función que lee el Excel y lo convierte a un dataframe
def fLeerExcel(ruta, libro, hoja, fila1):
    return pd.read_excel(ruta + libro, sheet_name=hoja, header=fila1)


# Ejecutar el script de un archivo
def fEjecutaArchivo(conexion,archivo):
    with open(os.getcwd()+archivo, 'r', encoding='utf-8') as archivo:
        script = archivo.read().upper()
    fEjecutaScript(conexion,script)
