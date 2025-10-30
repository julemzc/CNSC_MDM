import pandas as pd
import numpy as np

from A1_OperacionesBD import openWayu, openSimo, openEdl, openMDM, engineMDM
from A1_OperacionesBD import fConsultaTabla, fCopiarTablas, fConsultaScript, fCrearTabla
from A2_OperacionesDF import fAgregarPrefijo, rCifrarMD5, fEliminarColumnas, fCorregirInt, fAsignaTipos, rRetirar_tildes


# Tablas con información de Persona
def rListaPersona():
    lPersona = [[openWayu(),'fcd2','persona','mdm','z_persona_fcd'],
             [openWayu(),'uaa','jhi_user','mdm','z_persona_uaa'],
             [openSimo(),'public','usuario','mdm','z_persona_simo_usuario'],
             [openSimo(),'public','usuario_base','mdm','z_persona_simo_usuario_base'],
             [openEdl(),'public','stedelt_people','mdm','z_persona_edl'],
             [openEdl(),'public','stedelt_user','mdm','z_persona_user_edl']
            ]
    return lPersona


# Tabla Simo.ciudadano corrigiendo las fechas
def fTablaPersonaSimoCiu(bCopiar=True):
    if bCopiar:
        query = """
            select
            id,     apellido,    direccion,    envio_correo,
            case when fecha_expedicion between current_date - 50000 and current_date then fecha_expedicion else null end fecha_expedicion,
            case when fecha_nacimiento between current_date - 50000 and current_date then fecha_nacimiento else null end fecha_nacimiento,
            genero,    nacido_extranjero,    residente_extranjero,
            zipcodenacimiento,    zipcoderesidencia,    doc_identificacion, 
            municipio_nac_id,    municipio_res_id,    nivel_educacion_id,
            pais_nac_id,    pais_res_id,    tipo_documento_id,
            direccion_estandar,    latitud_direccion_reside,    longitud_direccion_reside,
            historico_aprueba_vrm,    acepta_notificaciones_recomendador,    solicita_recomendador
            ultima_informacion_actualizada,    estrato,    certificado_discapacidad,    grupo_etnico_id
            victima_conflicto,    hecho_victimizante_id,    otro_valor_victima_conflicto,
            doc_certificado_discapacidad,    discapacidad,     solicita_exclusion
            from public.ciudadano
            """
        dfSimoCiudadano = fConsultaScript(openSimo(),query)
        fCrearTabla(dfSimoCiudadano, engineMDM(), 'mdm','z_persona_simo_ciudadano')


# Crear tabla de numeros de documento que inician en cero
def fPersonaFcdCero(bCrear=True):
    if bCrear:
        query = """
        select 
        p0.id persona_0,
        p0.numero_documento_identificacion identificacion_0,
        pe.id persona_id,
        pe.numero_documento_identificacion::int4 identificacion
        from mdm.z_persona_fcd p0
        join mdm.z_persona_fcd pe on (p0.numero_documento_identificacion::int4::varchar = pe.numero_documento_identificacion)
        where p0.numero_documento_identificacion ilike '0%'
        """
        dfCero = fConsultaScript(openMDM(),query)
        fCrearTabla(dfCero, engineMDM(), 'mdm','y_temp_persona_cero')


# Define la tabla Persona
def fPersonaFcd():
    #Consulta tablas en DF
#    dfMunicipiosNacimiento = fConsultaTabla(openMDM(), 'plata', 'municipios_nacimiento')
#    dfMunicipiosExpedicion = fConsultaTabla(openMDM(), 'plata', 'municipios_expedicion')
    dfPersona = fConsultaTabla(openMDM(), 'mdm', 'z_persona_fcd')

    # Elimina las columnas con datos errados
    dfPersona = fEliminarColumnas(dfPersona)
#    dfPersona.drop(['lugar_expedicion_id','lugar_nacimiento_id'], axis=1, inplace=True)

    #Corregir datos de geografia
#    dfPersona = pd.merge(dfPersona,dfMunicipiosNacimiento[['lugar_nacimiento_rnec','mpio_nac_id']],on='lugar_nacimiento_rnec',how='left')
#    dfPersona = pd.merge(dfPersona,dfMunicipiosExpedicion[['departamento_expedicion_rnec','municipio_expedicion_rnec','mpio_exp_id']],on=['departamento_expedicion_rnec','municipio_expedicion_rnec'],how='left')
#    dfPersona.drop_duplicates(['id'], keep='first', inplace=True)

    # Renombra Columnas
    lColAntes = ['numero_documento_identificacion', 'tipo_documento_identificacion_id', 'primer_nombre', 'segundo_nombre', 'primer_apellido', 'segundo_apellido', 'sexo_id', 'mpio_nac_id', 'mpio_exp_id', 'estado_documento_rnec_id']
    lColDespues = ['numero_documento', 'tipo_documento_id', 'nombre1', 'nombre2', 'apellido1', 'apellido2', 'genero_id', 'lugar_nacimiento_id', 'lugar_expedicion_id', 'estado_documento_id']
    dfPersona.rename(columns=dict(zip(lColAntes, lColDespues)), inplace=True)

    # Elimina fechas erradas
    dfPersona['fecha_expedicion'] = pd.to_datetime(dfPersona['fecha_expedicion'], errors='coerce')
    dfPersona['fecha_expedicion'].fillna(pd.NaT, inplace=True)

    # Ajustes de tipo de dato
    for col in ['fecha_nacimiento','fecha_expedicion']:
        dfPersona[col] = pd.to_datetime(dfPersona[col])

    # Aplica cifrado a la fecha
    dfPersona['fecha_exped_cifrado'] = dfPersona['fecha_expedicion'].astype(str).apply(rCifrarMD5)

    # Campos a int
    for col in ['numero_documento','lugar_nacimiento_id','lugar_expedicion_id','estado_documento_id']:
        dfPersona[col] = fCorregirInt(dfPersona,col)

    # Eliminar los que inician en cero
    dfCero = fConsultaTabla(openMDM(), 'mdm', 'y_temp_persona_cero')
    dfPersona = dfPersona[~dfPersona['id'].isin(dfCero['persona_0'])]
    print(dfPersona.shape)
    dfPersona = dfPersona[['id', 'numero_documento', 'tipo_documento_id', 'nombre1', 'nombre2', 'apellido1', 'apellido2', 'genero_id', 'lugar_nacimiento_id', 'fecha_nacimiento', 'lugar_expedicion_id', 'fecha_expedicion', 'fecha_exped_cifrado', 'estado_documento_id']]

    dfPersona = dfPersona.sort_values('id', ascending=True).reset_index(level=None, drop=True, inplace=False, col_level=0, col_fill='')
    return dfPersona


def fPersonaSimo():
    # Consulta la tabla UsuarioBase y Ciudadano
    dfPersonaSimoUsuBas = fConsultaTabla(openMDM(), 'mdm', 'z_persona_simo_usuario_base')
    dfPersonaSimoCiu = fConsultaTabla(openMDM(), 'mdm', 'z_persona_simo_ciudadano')
    dfMunicipio = fConsultaTabla(openMDM(), 'mdm', 'y_municipio_base')

    # Renombrar columnas
    dfPersonaSimoUsuBas.rename(columns={'identificacion':'numero_documento',
                                        'nombre':'nombre1',
                                        'fecha_validacion_registraduria':'actualizacion_fecha'}, inplace = True)
    dfPersonaSimoCiu.rename(columns={'apellido':'apellido1',
                                    'genero':'genero_id',
                                    'nacido_extranjero':'es_extranjero'}, inplace = True)

    # Solo deja los CIUD
    dfPersonaSimoUsuBas = dfPersonaSimoUsuBas[dfPersonaSimoUsuBas['tipo']=='CIUD']

    # Elimina los de identificacion inhabilitada INHABILITADO_GLPI
    esNumerico = pd.to_numeric(dfPersonaSimoUsuBas['numero_documento'], errors='coerce').notnull()
    dfPersonaSimoUsuBas = dfPersonaSimoUsuBas[esNumerico]

    # Limpia cedulas erradas (muy grandes)
    dfTemp = dfPersonaSimoUsuBas[dfPersonaSimoUsuBas['numero_documento'].astype('float64') > pow(2,31)][['numero_documento']]
    for i, row in dfTemp.iterrows():
        dfPersonaSimoUsuBas.loc[i,'numero_documento'] = None

    # Ajustar nombres
    dfPersonaSimoUsuBas['nombre1'] = dfPersonaSimoUsuBas[['nombre1']].applymap(rRetirar_tildes)
    dfPersonaSimoCiu['apellido1'] = dfPersonaSimoCiu[['apellido1']].applymap(rRetirar_tildes)

    # Agrega el Id del genero
    dfPersonaSimoCiu['genero_id'].fillna(-1, inplace=True)
    dfPersonaSimoCiu['genero_id'].replace({'F': 1, 'M': 2}, inplace=True)
    dfPersonaSimoCiu['genero_id'] = np.where(~dfPersonaSimoCiu['genero_id'].isin([-1, 1, 2]), 3, dfPersonaSimoCiu['genero_id'])

    # Convierte las fechas a date
    for col in ['fecha_nacimiento','fecha_expedicion']:
        dfPersonaSimoCiu[col] = pd.to_datetime(dfPersonaSimoCiu[col])

    # corrige los municipios
    dfPersonaSimoCiu['old_lugar_id'] = fCorregirInt(dfPersonaSimoCiu,'municipio_nac_id')
    dfMunicipio['lugar_nacimiento_id'] = dfMunicipio['id']
    dfPersonaSimoCiu = pd.merge(dfPersonaSimoCiu,dfMunicipio[['old_lugar_id','lugar_nacimiento_id']],on=['old_lugar_id'],how='left')

    # Seleccionar las columnas
    dfPersonaSimoUsuBas = dfPersonaSimoUsuBas[['persona_id','id','numero_documento','tipo_documento_id','nombre1','actualizacion_fecha']]
    dfPersonaSimoCiu = dfPersonaSimoCiu[['id','apellido1','genero_id','es_extranjero','lugar_nacimiento_id','fecha_nacimiento','fecha_expedicion']]

    dfPersonaSimo = pd.merge(dfPersonaSimoUsuBas,dfPersonaSimoCiu,on='id',how='left')

    # corregir los int
    for col in ['persona_id','tipo_documento_id','numero_documento','genero_id','lugar_nacimiento_id']:
            dfPersonaSimo[col] = fCorregirInt(dfPersonaSimo,col)

    # ordenar el dataframe
    dfPersonaSimo = dfPersonaSimo[['id','numero_documento','tipo_documento_id','nombre1','apellido1','genero_id','es_extranjero',
                                   'lugar_nacimiento_id','fecha_nacimiento','fecha_expedicion','actualizacion_fecha','persona_id']]

    return dfPersonaSimo



def fUsuarioSimo():
    # Consulta tablas base
    dfPersonaSimoUsuBas = fConsultaTabla(openMDM(), 'mdm', 'z_persona_simo_usuario_base')
    dfPersonaSimoCiu = fConsultaTabla(openMDM(), 'mdm', 'z_persona_simo_ciudadano')
    dfPersonaSimoUsu = fConsultaTabla(openMDM(), 'mdm', 'z_persona_simo_usuario')
    
    # Filtra las columnas de usuario
    dfPersonaSimoUsuBas = dfPersonaSimoUsuBas[['id', 'tipo', 'login', 'email', 'doc_foto', 'aceptar_terminos', 'fecha_aceptacion']]
    dfPersonaSimoCiu = dfPersonaSimoCiu[['id','envio_correo','doc_identificacion','nivel_educacion_id']]
    dfPersonaSimoUsu = dfPersonaSimoUsu[['id','login','passwd','habilitado','email','codigo_verificacion']]
    dfPersonaSimoUsu = dfPersonaSimoUsu.rename(columns= {'id':'id_usuario', 'email':'email_usuario'})
    
    # Cruza las tablas
    dfUsuarioSimo = pd.merge(dfPersonaSimoUsuBas,dfPersonaSimoCiu,on='id',how='left')
    dfUsuarioSimo = pd.merge(dfPersonaSimoUsu,dfUsuarioSimo,on='login',how='left')

    # Renombra las columnas
    dfUsuarioSimo = dfUsuarioSimo.rename(
        columns= {'tipo':'tipo_usuario_id', 'login':'usuario', 'doc_identificacion':'ciu_documento_id', 'doc_foto':'ub_documento_id', 'nivel_educacion_id':'educacion_nivel_id', 'passwd':'contrasena', 'codigo_verificacion':'activacion_llave', 'habilitado':'estado_id'})

    # Ordena las columnas finales
    dfUsuarioSimo['email_igual'] = dfUsuarioSimo['email'] == dfUsuarioSimo['email_usuario']
    dfUsuarioSimo = dfUsuarioSimo[['id', 'id_usuario', 'tipo_usuario_id', 'usuario', 'contrasena', 'estado_id', 'email', 'email_usuario', 'email_igual', 'envio_correo', 'ciu_documento_id', 'ub_documento_id', 'educacion_nivel_id', 'activacion_llave', 'aceptar_terminos', 'fecha_aceptacion']]

    # Asigna el tipo de dato final
    for col in ['id_usuario','ciu_documento_id','ub_documento_id','educacion_nivel_id']:
            dfUsuarioSimo[col] = fCorregirInt(dfUsuarioSimo,col)

    for col in ['estado_id','envio_correo','aceptar_terminos','email_igual']:
        dfUsuarioSimo[col] = dfUsuarioSimo[col].astype(bool)             

    return dfUsuarioSimo