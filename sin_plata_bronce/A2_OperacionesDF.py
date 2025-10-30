import pandas as pd
from datetime import datetime

import numpy as np
import math

from sqlalchemy.types import String, Integer, Date, Float, BOOLEAN, BIGINT

import hashlib
from cryptography.fernet import Fernet

from unidecode import unidecode
import re


# Operaciones sobre datos

## Retirar Tildes df[[col]].applymap(rRetirar_tildes)
def rRetirar_tildes(value):
    return unidecode(str(value).strip().upper())


## Calcular la longitud del campo
def rTecho(maximo):
    return 2 ** math.ceil(math.log2(maximo*2))


# Criptografia
def rCifrarMD5(texto):
    md5_hash = hashlib.md5(texto.encode())
    return md5_hash.hexdigest()

def cifrar_fernet(texto):
    cifrado = fernet.encrypt(texto.encode())
    return cifrado

# Función para descifrar un texto utilizando Fernet
def decifrar_fernet(texto):
    descifrado = fernet.decrypt(texto).decode()
    return descifrado
"""
clave = b'Comision2023'
salt = b'QueEsElSalt'
B64 = base64.urlsafe_b64encode(hashlib.pbkdf2_hmac('sha256', clave, salt, 100000, dklen=32))
fernet = Fernet(B64)
"""

## Digito de verificación
# Función para usar con Applymap, recibe la columna de un dataframe
def rDV(rut):
    factores = [3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71]
    rut_ajustado=str.rjust(str(rut), 15, '0')
    s = sum(int(rut_ajustado[14-i]) * factores[i] for i in range(14)) % 11
    if s > 1:
        return 11 - s
    else:
        return s


# Operaciones con DataFrame

## Ajusta los tipos de datos de las columnas
# 1.Dataframe 2. Diccionario con las columnas y tipos de datos para ajustar forzados ej: {'fecha_exped_cifrado': String}
def fAsignaTipos___(df, dtDict=None):
    dty = df.dtypes.to_dict()
    dty = {}
    #Asigna los tipos de datos sqlAlchemy
    for col, dtype in df.dtypes.items():#    for col in dty:
        if dtDict and col in dtDict:#        if dtDict is not None and dtDict.get(col,None) is not None:
            dty[col] = dtDict[col]
            continue
#        else:
            print(col, dty[col])
        if dtype == 'object':#        if dty[col] == object:
            if pd.to_datetime(df[col], errors="ignore").dtype == np.dtype('datetime64[ns]'):
                dty[col] = Date
            else:
                largo = rTecho(df[col].str.len().max())
                dty[col] = String(largo)
        elif dty[col] == np.dtype('datetime64[ns]'):#        elif dty[col] == np.dtype('datetime64[ns]'):
            dty[col] = Date
        elif dtype == 'bool':#        elif dty[col] == np.dtype('bool'):
            dty[col] = BOOLEAN
        elif dtype in ['int64','float64']:#        elif dty[col] in ([int, np.dtype('int64'), np.dtype('float64')]):
            if (df[col] != df[col].fillna(0)).any():#            if df[round(df[col].fillna(0)) != df[col].fillna(0)][col].count() > 0:
                dty[col] = Float(precision=32, decimal_return_scale=None)
            elif df[col].max() < pow(2,30):
                dty[col] = Integer
            else:
                dty[col] = BIGINT
        print(col, dty[col])
    return dty


def fAsignaTipos(df, dtDict=None):
    dty = {}
    for col in df.columns:
        if dtDict and col in dtDict:
            dty[col] = dtDict[col]
            continue

        # Si no se especifica un tipo, se determina automáticamente
        dtype = df[col].dtype
        col_data = df[col]
        if (dtype == 'bool' or 
            (dtype == 'object' and all(isinstance(x, bool) or pd.isna(x) or x in ['True', 'False', 'true', 'false', 1, 0, '1', '0'] for x in col_data))):
            dty[col] = BOOLEAN
            continue

        if dtype == 'object':
            # ¿Parece fecha?
            if pd.to_datetime(df[col], errors="coerce").notna().all():
                dty[col] = Date
            else:
                maxlen = df[col].astype(str).str.len().max()
                dty[col] = String(rTecho(maxlen))
        
        elif np.issubdtype(dtype, np.datetime64):
            dty[col] = Date
        
        elif np.issubdtype(dtype, np.integer) or np.issubdtype(dtype, np.floating):
            if not np.allclose(df[col].fillna(0), df[col].fillna(0).round()):
                dty[col] = Float(precision=32)
            elif df[col].max() < 2**30:
                dty[col] = Integer
            else:
                dty[col] = BIGINT
        else:
            dty[col] = String(128)  # tipo por defecto si no se reconoce
        
        # Imprimir el tipo de dato asignado
        print(f"{col}: {dty[col]}")

    return dty


## Corregir columna de int
def fCorregirInt(df,columna):
    df[columna] = df[columna].fillna(-1).astype('int64')
    if df[columna].max() < pow(2,30):
        df[columna] = df[columna].astype('int32')
#    df[columna].replace({-1: None}, inplace=True)
    return df[columna]


def fCorregirDate(df,columna):
    df[columna] = df[columna].fillna('1900-01-01').astype('datetime64[ns]')
    return pd.to_datetime(df[columna])


## Eliminar Columnas
def fEliminarColumnas(df):
    columnas = [col for col in df.columns if df[col].notnull().any() and 'created' not in col and 'modified' not in col]
    return df[columnas]


## Agregar Prefijo
def fAgregarPrefijo(df,prefijo):
    for campo in df.columns:
        df = df.rename(columns={campo:prefijo+campo}, inplace=True)
    return df


# Pasar los vacios a nulos, se usa con df[[col]].applymap(rVaciosNulos)
def rVaciosNulos(valor):
    valor = re.sub(r'[\n\r\t,]+', ' ', valor).strip() if isinstance(valor, str) else valor
    return None if valor == '' else valor
