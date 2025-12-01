import json
import os

#year = "TV Special"
path = 'archive_ygrcrvr'
for file in os.listdir( path ) :
    file_path = os.path.join( path, file )
    with open( file_path, 'r', encoding = 'utf-8') as f :
        json_data = f.read()
        data = json.loads( json_data )

    for row in data :
        texte = str(row[ 'runtime' ]) 
        if texte :
            texte = texte.replace(" min","")
            texte = texte.replace(",","")
            row[ 'runtime' ] = int (texte)
            

    with open(file_path, "w", encoding="utf-8") as fw:
        json.dump(data, fw, ensure_ascii=False)



