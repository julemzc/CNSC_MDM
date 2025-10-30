import pandas as pd
import numpy as np
from sqlalchemy import String

from A1_OperacionesBD import engineMDM, openWayu, openCosteo, openSimo, openMDM
from A1_OperacionesBD import fConsultaTabla, fCrearTabla, fCopiarTablas, fLeerExcel
from A2_OperacionesDF import fAsignaTipos, fCorregirInt


# Lista de tablas de lugar y municipios
def rListaLugar():
    lLugar = [[openWayu(),'fcd2','lugar','bronce','lugar_fcd'],
             [openWayu(),'fcd2','municipio','bronce','municipio_fcd'],
             [openWayu(),'fcd2','municipio_categoria','rdm','municipio_categoria'],
             [openWayu(),'fcd2','vw_lugar_departamento','bronce','lugar_departamento_fcd'],
             [openWayu(),'fcd2','vw_lugar_municipio','bronce','municipio_vw_fcd'],
             [openWayu(),'fcd2','vw_lugar_centpoblado','bronce','lugar_centpoblado_fcd'],
             [openWayu(),'fcd2','vw_lugar_vereda','bronce','lugar_vereda_fcd'],
             [openWayu(),'rpcd_migracion','vw_municipios_nacimiento','bronce','municipios_nacimiento_fcd'],
             [openWayu(),'rpcd_migracion','vw_municipios_expedicion','bronce','municipios_expedicion_fcd'],
             [openCosteo(),'public','lugar','bronce','lugar_costeo'],
             [openSimo(),'public','municipio','bronce','municipio_simo']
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
        fCrearTabla(dfPais,engineMDM(),'plata','pais_base',td,bCrear)
    return fConsultaTabla(openMDM(), 'plata', 'pais_base')


# Consulta de departamentos
def rDepartamento(bCrear=True):
    if bCrear:
        dfDepartamento = fConsultaTabla(openMDM(), 'bronce', 'lugar_departamento_fcd')
        dfDepartamento['dane'] = dfDepartamento['cod_dane']
        dfDepartamento['id'] = fCorregirInt(dfDepartamento,'cod_dane')
        dfDepartamento['nombre'] = dfDepartamento['nombredepto'].str.upper()
        dfDepartamento['municipio_capital_id'] = dfDepartamento['id'] * 1000 + 1
        dfDepartamento['pais_id'] = 1
        dfDepartamento.rename(columns={'iddepto':'old_lugar_id'}, inplace=True)
        dfDepartamento = dfDepartamento[['id','nombre','dane','municipio_capital_id','pais_id','old_lugar_id']]

        dfDepartamento = dfDepartamento.append({'id':-1, 'nombre':'NO APLICA'}, ignore_index=True)
        fCrearTabla(dfDepartamento,engineMDM(),'plata','departamento_base',None,bCrear)
    return fConsultaTabla(openMDM(), 'plata', 'departamento_base')


# Consulta de los municipios
def rMunicipio(bCrear=True):
    if bCrear:
        # Tabla fcd2.vw_lugar_municipio
        dfMunicipio = fConsultaTabla(openMDM(), 'bronce', 'municipio_vw_fcd')
        dfMunicipio['dane'] = dfMunicipio['coddane_municipio']
        dfMunicipio['id'] = fCorregirInt(dfMunicipio,'coddane_municipio')
        dfMunicipio['departamento_id'] = fCorregirInt(dfMunicipio,'coddane_depto')
        dfMunicipio['nombre'] = dfMunicipio['nombmunicipio'].str.upper()
        dfMunicipio.rename(columns={'municipio_pdet':'predeterminado','idmunicipio':'old_lugar_id'}, inplace=True)
        dfMunicipio = dfMunicipio[['id', 'dane', 'nombre', 'latitud', 'longitud', 'predeterminado', 'departamento_id', 'old_lugar_id']].sort_values('id', ascending=True).reset_index(drop=True)

        # Tabla simo.municipio
        dfMunicipioSimo = fConsultaTabla(openMDM(), 'bronce', 'municipio_simo')
        dfMunicipioSimo.drop_duplicates(['cod_dane'], keep='first', inplace = True)
        dfMunicipioSimo.rename(columns={'id':'simo_id','cod_dane':'id'}, inplace=True)
        dfMunicipio = pd.merge(dfMunicipio, dfMunicipioSimo[['id','simo_id']], on=['id'], how='left')

        # Tabla fcd2.municipio
        dfMunFcd = fConsultaTabla(openMDM(), 'bronce', 'municipio_fcd')
        dfMunFcd.rename(columns={'id':'old_lugar_id'}, inplace=True)
        dfMunicipio = pd.merge(dfMunicipio, dfMunFcd[['old_lugar_id','municipio_categoria_id']], on=['old_lugar_id'], how='left')

        # Corregir indices
        dfMunicipio['simo_id'] = fCorregirInt(dfMunicipio,'simo_id')
        dfMunicipio['municipio_categoria_id'] = fCorregirInt(dfMunicipio,'municipio_categoria_id')

        # Crear tabla municipio
        dfMunicipio = dfMunicipio.append({'id':-1, 'nombre':'NO APLICA', 'predeterminado':False}, ignore_index=True)
        fCrearTabla(dfMunicipio,engineMDM(),'plata','municipio_base',None,bCrear)
    return fConsultaTabla(openMDM(), 'plata', 'municipio_base')


# Consulta de Centros Poblados y Veredas
def rAreaRural(bCrear=True):
    if bCrear:
        dfCoordenadas = fConsultaTabla(openMDM(), 'bronce', 'lugar_fcd')
        dfCoordenadas = dfCoordenadas.rename(columns={'id':'old_lugar_id','coord_y':'latitud','coord_x':'longitud'})
        dfCoordenadas['latitud'] = dfCoordenadas['latitud'].replace(0.0, np.nan)
        dfCoordenadas['longitud'] = dfCoordenadas['longitud'].replace(0.0, np.nan)
        
        dfPoblado = fConsultaTabla(openMDM(), 'bronce', 'lugar_centpoblado_fcd')
        dfPoblado['id'] = '4'+dfPoblado['coddane_cpoblado']
        dfPoblado = dfPoblado.rename(columns={'coddane_cpoblado':'dane', 'nombcpoblado':'nombre', 'idcentpoblado':'old_lugar_id', 'coddane_depto':'departamento_id', 'coddane_municipio':'municipio_id'})
        dfPoblado['area_rural_tipo_id'] = 4
        dfPoblado = pd.merge(dfPoblado,dfCoordenadas[['old_lugar_id','latitud','longitud']], on=['old_lugar_id'],how='left')
        dfPoblado = dfPoblado[['id', 'dane', 'nombre', 'latitud', 'longitud', 'area_rural_tipo_id', 'departamento_id', 'municipio_id', 'old_lugar_id']]

        dfVereda = fConsultaTabla(openMDM(), 'bronce', 'lugar_vereda_fcd')
        dfVereda['id'] = '5'+dfVereda['coddane_vereda']
        dfVereda = dfVereda.rename(columns={'coddane_vereda':'dane', 'nombvereda':'nombre', 'idlugarvereda':'old_lugar_id', 'coddane_depto':'departamento_id', 'coddane_municipio':'municipio_id'})
        dfVereda['area_rural_tipo_id'] = 5
        dfVereda = pd.merge(dfVereda,dfCoordenadas[['old_lugar_id','latitud','longitud']], on=['old_lugar_id'],how='left')
        dfVereda = dfVereda[['id', 'dane', 'nombre', 'latitud', 'longitud', 'area_rural_tipo_id', 'departamento_id', 'municipio_id', 'old_lugar_id']]

        dfRural = pd.concat([dfPoblado, dfVereda], ignore_index=True)

        for col in ['id','municipio_id','departamento_id','old_lugar_id']:
            dfRural[col] = fCorregirInt(dfRural,col)

        dfRural = dfRural.append({'id':-1, 'nombre':'NO APLICA'}, ignore_index=True)
        fCrearTabla(dfRural,engineMDM(),'plata','area_rural_base',None,bCrear)
    return fConsultaTabla(openMDM(), 'plata', 'area_rural_base')


def rLugar(bCrear=True):
    if bCrear:
        dfPais = fConsultaTabla(openMDM(), 'plata', 'pais_base')
        dfPais['lugar_tipo_id'] = 1
        dfPais['pais_id'] = dfPais['id']
        dfPais['departamento_id'] = -1
        dfPais['municipio_id'] = -1
        dfPais['area_rural_id'] = -1
        dfPais = dfPais[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfDepartamento = fConsultaTabla(openMDM(), 'plata', 'departamento_base')
        dfDepartamento['lugar_tipo_id'] = 2
        dfDepartamento['departamento_id'] = dfDepartamento['id']
        dfDepartamento['municipio_id'] = -1
        dfDepartamento['area_rural_id'] = -1
        dfDepartamento = dfDepartamento[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfMunicipio = fConsultaTabla(openMDM(), 'plata', 'municipio_base')
        dfMunicipio['lugar_tipo_id'] = 3
        dfMunicipio['pais_id'] = 1
        dfMunicipio['municipio_id'] = dfMunicipio['id']
        dfMunicipio['area_rural_id'] = -1
        dfMunicipio = dfMunicipio[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfRural = fConsultaTabla(openMDM(), 'plata', 'area_rural_base')
        dfRural['lugar_tipo_id'] = 4
        dfRural['pais_id'] = 1
        dfRural['area_rural_id'] = dfRural['id']
        dfRural = dfRural[['id','lugar_tipo_id','pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']]

        dfLugar = pd.concat([dfPais, dfDepartamento, dfMunicipio, dfRural], ignore_index=True)
        dfLugar = dfLugar[(dfLugar['id'] > 0) | (dfLugar['lugar_tipo_id'] == 1)]
        for col in ['pais_id','departamento_id','municipio_id','area_rural_id','old_lugar_id']:
            dfLugar[col] = fCorregirInt(dfLugar,col)

        fCrearTabla(dfLugar,engineMDM(),'plata','lugar_base',None,bCrear)
        with engineMDM().connect() as con:
            con.execute('ALTER TABLE plata.lugar_base ADD CONSTRAINT fk_lugar_pais FOREIGN KEY (pais_id) REFERENCES plata.pais_base(id);')
            con.execute('ALTER TABLE plata.lugar_base ADD CONSTRAINT fk_lugar_departamento FOREIGN KEY (departamento_id) REFERENCES plata.departamento_base(id);')
            con.execute('ALTER TABLE plata.lugar_base ADD CONSTRAINT fk_lugar_municipio FOREIGN KEY (municipio_id) REFERENCES plata.municipio_base(id);')
            con.execute('ALTER TABLE plata.lugar_base ADD CONSTRAINT fk_lugar_area_rural FOREIGN KEY (area_rural_id) REFERENCES plata.area_rural_base(id);')

    return fConsultaTabla(openMDM(), 'plata', 'lugar_base')


# Consulta de los municipios de nacimiento
def rMunicipiosNacimiento(dfLugar):
    dfMunicipiosNacimiento = fConsultaTabla(openMDM(), 'bronce', 'municipios_nacimiento_fcd')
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
    fCrearTabla(dfMunicipiosNacimiento, engineMDM(), 'plata', 'municipios_nacimiento', None)
    return dfMunicipiosNacimiento
#dt = {'id_coinciden':BOOLEAN}


# Consulta de los municipios de expedición
def rMunicipiosExpedicion(dfLugar):
    dfMunicipiosExpedicion = fConsultaTabla(openMDM(), 'bronce', 'municipios_expedicion_fcd')
    dfMunicipiosExpedicion.drop_duplicates(['departamento_expedicion_rnec','municipio_expedicion_rnec','old_lugar_id'], keep='first', inplace = True)
    dfMunicipiosExpedicion = pd.merge(dfMunicipiosExpedicion,dfLugar[['id','old_lugar_id']],on='old_lugar_id',how='left')
    dfMunicipiosExpedicion = dfMunicipiosExpedicion.rename(columns={'id':'mpio_exp_id'})
    
    for col in ['lugar_expedicion_id','old_lugar_id']:
        dfMunicipiosExpedicion[col] = fCorregirInt(dfMunicipiosExpedicion,col)
    dfMunicipiosExpedicion['igual'] = dfMunicipiosExpedicion['igual'].astype(bool)
    fCrearTabla(dfMunicipiosExpedicion, engineMDM(), 'plata', 'municipios_expedicion', None)
    return dfMunicipiosExpedicion

#valores_no_numericos = dfPersonaSimo.loc[~pd.to_numeric(dfPersonaSimo['sub_identificacion'], errors='coerce').notna()]
