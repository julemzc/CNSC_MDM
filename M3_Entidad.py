import pandas as pd

from A1_OperacionesBD import openWayu, openEdl, openSimo, openSiep, openMDM, engineMDM
from A1_OperacionesBD import fCrearTabla, fConsultaTabla, fCopiarTablas, fLeerExcel, fEjecutaScript
from A2_OperacionesDF import fAsignaTipos


def rListaEntidad():
    lEntidad = [[openSimo(),'public','entidad','bronce','entidad_simo'],
                [openWayu(),'fcd2','entidad','bronce','entidad_fcd'],
                [openEdl(),'public','stedelt_organization','bronce','entidad_edl'],
                [openSiep(),'usrentidades','entidades','bronce','entidad_siep']
               ]
    return lEntidad


def rExcelEntidad(carpeta, archivo, hojas, bCrear=True):
    lista = ['entidad_sigep','entidad_indices','entidad_rdm']
    if bCrear:
        for ho, li in zip(hojas,lista):
            dfExcel = fLeerExcel(carpeta,archivo,ho,0)
            fCrearTabla(dfExcel,engineMDM(),'bronce',li,None,False)


def fCrearEntidadRD(dfRDM, miEsquema, miTabla, miOrigen):
    df = dfRDM[dfRDM['tabla'] == miTabla]
    df['nombre'] = df.apply(miOrigen, axis=1).str.upper()
    df = df[['id','nombre']]
    fCrearTabla(df, engineMDM(),miEsquema,f'entidad_{miTabla}',None,True)


def rEntidadRDM(esquema):
    # igualar rdm de cada columna
    script = """
    update bronce.entidad_siep set id_carrera = -1 where id_carrera in (0,4); -- t_carrera SISTEMA
    update bronce.entidad_siep set id_entidad_estado = -1 where id_entidad_estado = 0; -- t_estado_enditad ESTADO
    update bronce.entidad_siep set id_estructura_estado = -1 where coalesce(id_estructura_estado,0) in (0,10); -- t_estructura_estado CLASIFICACION ORGANICA
    update bronce.entidad_siep set id_grupo = -1 where id_grupo = 99; -- t_grupo ORDEN
    update bronce.entidad_siep set id_sector = -1 where id_sector = 0; -- t_sector SECTOR
    update bronce.entidad_siep set id_tipo = -1 where id_tipo = 100; -- t_tipo NATURALEZA_JURIDICA
    update bronce.entidad_siep set id_tipo = 6 where id_tipo = 33;
    update bronce.entidad_siep set id_tipo = 10 where id_tipo = 26;
    update bronce.entidad_siep set id_tipo = 12 where id_tipo = 31;
    update bronce.entidad_siep set id_tipo2 = -1 where coalesce(id_tipo2,0) = 0; -- t_tipo2 NIVEL
    """
    fEjecutaScript(openMDM(),script)

    # consulta tabla entidad_rdm
    dfRDM = fConsultaTabla(openMDM(), 'bronce', 'entidad_rdm')

    fCrearEntidadRD(dfRDM, esquema, 'orden', lambda row: row['siep']
                    if row['id'] == 6 else 'Otras'
                    if row['id'] == -1 else 'Nacional'
                    if row['id'] == 1 else row['fp'])

    fCrearEntidadRD(dfRDM, esquema, 'clasificacion', lambda row: row['siep']
                    if row['id'] == 9 else row['sigep'])
    
    fCrearEntidadRD(dfRDM, esquema, 'sector', lambda row: row['sigep'])
    
    fCrearEntidadRD(dfRDM, esquema, 'nivel', lambda row: row['sigep'])

    fCrearEntidadRD(dfRDM, esquema, 'institucion', lambda row: row['siep'])
    
    fCrearEntidadRD(dfRDM, esquema, 'carrera', lambda row: row['siep'])

    fCrearEntidadRD(dfRDM, esquema, 'naturaleza', lambda row: row['siep']
                    if row['id'] in [4,6,7,12,13,15,17,30] else row['sigep'])
    

def rEntidadMD():
    
    
    return 0







"""
update bronce.entidad_edl
set status = 0
where organization_id in(
430,1004,2745,2203,2142,2220,793,2466,474,5322,193,592,391,5182,2239,94,1543,2266,2301,2794,2460,2433,1529,137,2241,2204,2570,2318,871,2260,2778,2259,343,2316,509,2766,2539,1685,1340,250,4304,3378,3422,2948,2337,3819,3820,3823,3824,3825,1763,3835,3894,4470,1541,4531,2297,2278,2417,3912,1838,4002,2929,2048,3051,4070,4150,2317
);


update bronce.entidad_simo
set telefonos = trim(regexp_replace(telefonos, E'[\\n\\r\\t,]+', ' ', 'g'))
where telefonos != trim(regexp_replace(telefonos, E'[\\n\\r\\t,]+', ' ', 'g'));


update bronce.entidad_simo set id_entidad_fcd = 5053 where id = 237211088; --CONCEJO DE ACEVEDO
update bronce.entidad_simo set id_entidad_fcd = 347 where id = 10193; --CONCEJO DE GRAMALOTE

update bronce.entidad_simo set nombre = 'CUERPO OFICIAL BOMBEROS RIOSUCIO' where id = 216197742; --ALCALDIA DE RIOSUCIO CALDAS



--fcd
update bronce.entidad_fcd set id_simo = 10193 where id = 34,7; --CONCEJO DE GRAMALOTE
update bronce.entidad_fcd set id_simo = 309848124 where id = 940; --PERSONERÍA DE EL PEÑOL - NARIÑO
update bronce.entidad_fcd set id_simo = 10481 where id = 1066; --PERSONERÍA DE SUÁREZ - TOLIMA
update bronce.entidad_fcd set id_simo = 297152781 where id = 4043; --PERSONERÍA SUÁREZ - CAUCA
update bronce.entidad_fcd set id_simo = 1219 where id = 4345; --ALCALDÍA DE CUCUNUBÁ
update bronce.entidad_fcd set id_simo = 237211088 where id = 5053; --CONCEJO DE GRAMALOTE

update bronce.entidad_fcd set id_siep = 6510 where id = 6511; --INSTITUTO DE CULTURA Y TURISMO DE YOPAL
update bronce.entidad_fcd set id_siep = 6522 where id = 6514;--E.S.E UNIVERSITARIA DEL ATLANTICO

update bronce.entidad_fcd set nit = 890201190 where id = 2181;--PERSONERÍA DE PUERTO WILCHES
"""