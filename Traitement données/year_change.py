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
        texte = str( row[ 'year' ] )
        #texte = texte.strip()
        if texte :
            row[ 'year' ] = int(texte)
            #if texte == "TV Special":
                #row['year'] = "0"
            #if texte[ :4 ] == "III)" :
                #row[ 'year' ] = texte[4:]

    with open(file_path, "w", encoding="utf-8") as fw:
        json.dump(data, fw, ensure_ascii=False)



