# Este script copia documentos de una colección de Firestore de un proyecto a otro.
# Se utiliza para replicar la colección 'config-respuestas-streaming' de 'data-dev' a 'data-prd'.
# Asegúrate de tener las credenciales de Google Cloud configuradas en tu entorno.
# pip install --upgrade google-cloud-firestore
# gcloud auth application-default login
# gcloud config set project afp-data-dev


from google.cloud import firestore

# Proyecto origen
client_dev = firestore.Client(project="afp-data-dev", database="omnicanal")

# Proyecto destino
client_prd = firestore.Client(project="afp-data-prd", database="omnicanal")

# Nombre de la colección a replicar
collection_name = "config-respuestas-streaming"
document_ids = ["configuraciones", "textos-intro", "textos-notificacion"]

# Leer documentos del proyecto origen
for doc_id in document_ids:
    doc_ref = client_dev.collection(collection_name).document(doc_id)
    doc = doc_ref.get()

    if doc.exists:
        data = doc.to_dict()

        # Si es el documento 'configuraciones', sobrescribir campos específicos
        if doc_id == "configuraciones":
            data["habilitarIntro"] = False
            data["habilitarNotificaciones"] = False
            data["whitelist"] = []

        # Escribir en el proyecto destino
        dest_ref = client_prd.collection(collection_name).document(doc_id)
        dest_ref.set(data)

        print(f"✅ Documento '{doc_id}' copiado con éxito.")
    else:
        print(f"⚠️ Documento '{doc_id}' no existe en el origen.")