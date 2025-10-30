import pandas as pd
import numpy as np
from sqlalchemy import String

from A1_OperacionesBD import engineMDM, openWayu, openCosteo, openSimo, openMDM
from A1_OperacionesBD import fConsultaTabla, fCrearTabla, fCopiarTablas, fLeerExcel
from A2_OperacionesDF import fAsignaTipos, fCorregirInt


# Lista de tablas de lugar y municipios
def rListaLugar():
    lLugar = [[openWayu(),'fcd2','lugar','mdm','z_lugar_fcd'],
             [openWayu(),'fcd2','municipio','mdm','z_municipio_fcd'],
             [openWayu(),'fcd2','municipio_categoria','mdm','z_municipio_categoria'],
             [openWayu(),'fcd2','vw_lugar_departamento','mdm','z_lugar_departamento_fcd'],
             [openWayu(),'fcd2','vw_lugar_municipio','mdm','z_municipio_vw_fcd'],
             [openWayu(),'fcd2','vw_lugar_centpoblado','mdm','z_lugar_centpoblado_fcd'],
             [openWayu(),'fcd2','vw_lugar_vereda','mdm','z_lugar_vereda_fcd'],
             [openWayu(),'fcd2','vw_municipios_nacimiento','mdm','z_municipios_nacimiento_fcd'],
             [openWayu(),'fcd2','vw_municipios_expedicion','mdm','z_municipios_expedicion_fcd'],
             [openCosteo(),'public','lugar','mdm','z_lugar_costeo'],
             [openSimo(),'public','municipio','mdm','z_municipio_simo']
            ]
    return lLugar


# Lista de países leídas desde el excel
def rPais(carpeta, archivo, hoja, bCrear=True):
    if bCrear:
        dfPais = fLeerExcel(carpeta,archivo,hoja,0)
        dfPais['codigo'] = dfPais['codigo'].apply(lambda x:'{:.0f}'.format(x)).str.zfill(3)
        td = {
            'siglas' : String(3),
            'codigo' : String(3),
            }
        fCrearTabla(dfPais,engineMDM(),'mdm','z_pais_base',td,bCrear)
    return fConsultaTabla(openMDM(), 'mdm', 'z_pais_base')


# Consulta de departamentos
def rDepartamento(bCrear=True):
    if bCrear:
        dfDepartamento = fConsultaTabla(openMDM(), 'mdm', 'z_lugar_departamento_fcd')
        dfDepartamento['dane'] = dfDepartamento['cod_dane']
        dfDepartamento['id'] = fCorregirInt(dfDepartamento,'cod_dane')
        dfDepartamento['nombre'] = dfDepartamento['nombredepto'].str.upper()
        dfDepartamento['municipio_capital_id'] = dfDepartamento['id'] * 1000 + 1
        dfDepartamento['pais_id'] = 1
        dfDepartamento.rename(columns={'iddepto':'old_lugar_id'}, inplace=True)
        dfDepartamento = dfDepartamento[['id','nombre','dane','municipio_capital_id','pais_id','old_lugar_id']]
        dfDepartamento = pd.concat([ dfDepartamento, pd.DataFrame([{'id': -1, 'nombre': 'NO APLICA'}]) ], ignore_index=True)
#        dfDepartamento = dfDepartamento.append({'id':-1, 'nombre':'NO APLICA'}, ignore_index=True)
        fCrearTabla(dfDepartamento,engineMDM(),'mdm','z_departamento_base', None, bCrear)
    return fConsultaTabla(openMDM(), 'mdm', 'z_departamento_base')


# Consulta de los municipios
def rMunicipio(bCrear=True):
    if bCrear:
        # Tabla fcd2.vw_lugar_municipio
        dfMunicipio = fConsultaTabla(openMDM(), 'mdm', 'z_municipio_vw_fcd')
        dfMunicipio['dane'] = dfMunicipio['coddane_municipio']
        dfMunicipio['id'] = fCorregirInt(dfMunicipio,'coddane_municipio')
        dfMunicipio['departamento_id'] = fCorregirInt(dfMunicipio,'coddane_depto')
        dfMunicipio['nombre'] = dfMunicipio['nombmunicipio'].str.upper()
        dfMunicipio.rename(columns={'municipio_pdet':'predeterminado','idmunicipio':'old_lugar_id'}, inplace=True)
        dfMunicipio = dfMunicipio[['id', 'dane', 'nombre', 'latitud', 'longitud', 'predeterminado', 'departamento_id', 'old_lugar_id']].sort_values('id', ascending=True).reset_index(drop=True)

        # Tabla simo.municipio
        dfMunicipioSimo = fConsultaTabla(openMDM(), 'mdm', 'z_municipio_simo')
        dfMunicipioSimo.drop_duplicates(['cod_dane'], keep='first', inplace = True)
        dfMunicipioSimo.rename(columns={'id':'simo_id','cod_dane':'id'}, inplace=True)
        dfMunicipio = pd.merge(dfMunicipio, dfMunicipioSimo[['id','simo_id']], on=['id'], how='left')

        # Tabla fcd2.municipio
        dfMunFcd = fConsultaTabla(openMDM(), 'mdm', 'z_municipio_fcd')
        dfMunFcd.rename(columns={'id':'old_lugar_id'}, inplace=True)
        dfMunicipio = pd.merge(dfMunicipio, dfMunFcd[['old_lugar_id','municipio_categoria_id']], on=['old_lugar_id'], how='left')

        # Corregir indices
        dfMunicipio['simo_id'] = fCorregirInt(dfMunicipio,'simo_id')
        dfMunicipio['municipio_categoria_id'] = fCorregirInt(dfMunicipio,'municipio_categoria_id')

        # Crear tabla municipio
#        dfMunicipio = dfMunicipio.append({'id':-1, 'nombre':'NO APLICA', 'predeterminado':False}, ignore_index=True)
        dfMunicipio = pd.concat([dfMunicipio, pd.DataFrame([{'id':-1, 'nombre':'NO APLICA', 'predeterminado':False}])], ignore_index=True)
        fCrearTabla(dfMunicipio,engineMDM(),'mdm','y_municipio_base', None, bCrear)
    return fConsultaTabla(openMDM(), 'mdm', 'y_municipio_base')


# Consulta de Centros Poblados y Veredas
def rAreaRural(bCrear=True):
    if bCrear:
        dfCoordenadas = fConsultaTabla(openMDM(), 'mdm', 'z_lugar_fcd')
        dfCoordenadas = dfCoordenadas.rename(columns={'id':'old_lugar_id','coord_y':'latitud','coord_x':'longitud'})
        dfCoordenadas['latitud'] = dfCoordenadas['latitud'].replace(0.0, np.nan)
        dfCoordenadas['longitud'] = dfCoordenadas['longitud'].replace(0.0, np.nan)
        
        dfPoblado = fConsultaTabla(openMDM(), 'mdm', 'z_lugar_centpoblado_fcd')
        dfPoblado['id'] = '4'+dfPoblado['coddane_cpoblado']
        dfPoblado = dfPoblado.rename(columns={'coddane_cpoblado':'dane', 'nombcpoblado':'nombre', 'idcentpoblado':'old_lugar_id', 'coddane_depto':'departamento_id', 'coddane_municipio':'municipio_id'})
        dfPoblado['area_rural_tipo_id'] = 4
        dfPoblado = pd.merge(dfPoblado,dfCoordenadas[['old_lugar_id','latitud','longitud']], on=['old_lugar_id'],how='left')
        dfPoblado = dfPoblado[['id', 'dane', 'nombre', 'latitud', 'longitud', 'area_rural_tipo_id', 'departamento_id', 'municipio_id', 'old_lugar_id']]

        dfVereda = fConsultaTabla(openMDM(), 'mdm', 'z_lugar_vereda_fcd')
        dfVereda['id'] = '5'+dfVereda['coddane_vereda']
        dfVereda = dfVereda.rename(columns={'coddane_vereda':'dane', 'nombvereda':'nombre', 'idlugarvereda':'old_lugar_id', 'coddane_depto':'departamento_id', 'coddane_municipio':'municipio_id'})
        dfVereda['area_rural_tipo_id'] = 5
        dfVereda = pd.merge(dfVereda,dfCoordenadas[['old_lugar_id','latitud','longitud']], on=['old_lugar_id'],how='left')
        dfVereda = dfVereda[['id', 'dane', 'nombre', 'latitud', 'longitud', 'area_rural_tipo_id', 'departamento_id', 'municipio_id', 'old_lugar_id']]

        dfRural = pd.concat([dfPoblado, dfVereda], ignore_index=True)

        for col in ['id','municipio_id','departamento_id','old_lugar_id']:
            dfRural[col] = fCorregirInt(dfRural,col)

#        dfRural = dfRural.append({'id':-1, 'nombre':'NO APLICA'}, ignore_index=True)
        dfRural = pd.concat([dfRural, pd.DataFrame([{'id':-1, 'nombre':'NO APLICA'}])], ignore_index=True)
        fCrearTabla(dfRural,engineMDM(),'mdm','y_area_rural_base',None,bCrear)
    return fConsultaTabla(openMDM(), 'mdm', 'y_area_rural_base')


def rLugar(bCrear=True):
    if bCrear:
        dfPais = fConsultaTabla(openMDM(), 'mdm', 'z_pais_base')
        dfPais['lugar_tipo_id'] = 1
        dfPais['pais_id'] = dfPais['id']
        dfPais['departamento_id'] = -1
        dfPais['municipio_id'] = -1
        dfPais['area_rural_id'] = -1
        dfPais = dfPais[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfDepartamento = fConsultaTabla(openMDM(), 'mdm', 'z_departamento_base')
        dfDepartamento['lugar_tipo_id'] = 2
        dfDepartamento['departamento_id'] = dfDepartamento['id']
        dfDepartamento['municipio_id'] = -1
        dfDepartamento['area_rural_id'] = -1
        dfDepartamento = dfDepartamento[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfMunicipio = fConsultaTabla(openMDM(), 'mdm', 'y_municipio_base')
        dfMunicipio['lugar_tipo_id'] = 3
        dfMunicipio['pais_id'] = 1
        dfMunicipio['municipio_id'] = dfMunicipio['id']
        dfMunicipio['area_rural_id'] = -1
        dfMunicipio = dfMunicipio[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfRural = fConsultaTabla(openMDM(), 'mdm', 'y_area_rural_base')
        dfRural['lugar_tipo_id'] = 4
        dfRural['pais_id'] = 1
        dfRural['area_rural_id'] = dfRural['id']
        dfRural = dfRural[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfLugar = pd.concat([dfPais, dfDepartamento, dfMunicipio, dfRural], ignore_index=True)
        dfLugar = dfLugar[(dfLugar['id'] > 0) | (dfLugar['lugar_tipo_id'] == 1)]
        for col in ['pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']:
            dfLugar[col] = fCorregirInt(dfLugar,col)

        fCrearTabla(dfLugar,engineMDM(),'mdm','y_lugar_base',None,bCrear)
        with engineMDM().connect() as con:
            con.execute('ALTER TABLE mdm.y_lugar_base ADD CONSTRAINT fk_lugar_pais FOREIGN KEY (pais_id) REFERENCES mdm.z_pais_base(id);')
            con.execute('ALTER TABLE mdm.y_lugar_base ADD CONSTRAINT fk_lugar_departamento FOREIGN KEY (departamento_id) REFERENCES mdm.z_departamento_base(id);')
            con.execute('ALTER TABLE mdm.y_lugar_base ADD CONSTRAINT fk_lugar_municipio FOREIGN KEY (municipio_id) REFERENCES mdm.y_municipio_base(id);')
            con.execute('ALTER TABLE mdm.y_lugar_base ADD CONSTRAINT fk_lugar_area_rural FOREIGN KEY (area_rural_id) REFERENCES mdm.y_area_rural_base(id);')
            con.execute('ALTER TABLE mdm.y_lugar_base ADD CONSTRAINT fk_lugar_tipo FOREIGN KEY (lugar_tipo_id) REFERENCES mdm.y_lugar_tipo(id);')

    return fConsultaTabla(openMDM(), 'mdm', 'y_lugar_base')


# Consulta de los municipios de nacimiento
def rMunicipiosNacimiento(dfLugar):
    dfMunicipiosNacimiento = fConsultaTabla(openMDM(), 'mdm', 'z_municipios_nacimiento_fcd')
    dfMunicipiosNacimiento = (
        dfMunicipiosNacimiento
        .dropna(subset=['ln_mpio_id'])
        .astype({'ln_mpio_id': int})
        .loc[dfMunicipiosNacimiento['ord'] == 1]
        .drop_duplicates(['lugar_nacimiento_rnec', 'ln_mpio_id'], keep='first')
        .rename(columns={'ln_mpio_id': 'old_lugar_id'})
    )
    dfMunicipiosNacimiento = pd.merge(dfMunicipiosNacimiento,dfLugar[['id','old_lugar_id']],on='old_lugar_id',how='left')
    dfMunicipiosNacimiento = dfMunicipiosNacimiento.rename(columns={'id':'mpio_nac_id'})
    
    for col in ['ord','lugar_nacimiento_id','old_lugar_id','id_detalle','total_personas','mpio_nac_id']:
        dfMunicipiosNacimiento[col] = fCorregirInt(dfMunicipiosNacimiento,col)
    dfMunicipiosNacimiento['id_coinciden'] = dfMunicipiosNacimiento['id_coinciden'].astype(bool)
    fCrearTabla(dfMunicipiosNacimiento, engineMDM(), 'mdm', 'y_municipios_nacimiento', None)
    return dfMunicipiosNacimiento
#dt = {'id_coinciden':BOOLEAN}


# Consulta de los municipios de expedición
def rMunicipiosExpedicion(dfLugar):
    dfMunicipiosExpedicion = fConsultaTabla(openMDM(), 'mdm', 'z_municipios_expedicion_fcd')
    dfMunicipiosExpedicion.drop_duplicates(['departamento_expedicion_rnec','municipio_expedicion_rnec','old_lugar_id'], keep='first', inplace = True)
    dfMunicipiosExpedicion = pd.merge(dfMunicipiosExpedicion,dfLugar[['id','old_lugar_id']],on='old_lugar_id',how='left')
    dfMunicipiosExpedicion = dfMunicipiosExpedicion.rename(columns={'id':'mpio_exp_id'})
    
    for col in ['lugar_expedicion_id','old_lugar_id']:
        dfMunicipiosExpedicion[col] = fCorregirInt(dfMunicipiosExpedicion,col)
    dfMunicipiosExpedicion['igual'] = dfMunicipiosExpedicion['igual'].astype(bool)
    fCrearTabla(dfMunicipiosExpedicion, engineMDM(), 'mdm', 'y_municipios_expedicion', None)
    return dfMunicipiosExpedicion

#valores_no_numericos = dfPersonaSimo.loc[~pd.to_numeric(dfPersonaSimo['sub_identificacion'], errors='coerce').notna()]
