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
        for i in range( len( row[ 'genre' ] ) ):
            texte = str( row[ 'genre' ][i] )
            #texte = texte.strip()
            if texte :
                if "Reality-TV" in texte:
                    row['genre'][i] = "Reality-TV"

    with open(file_path, "w", encoding="utf-8") as fw:
        json.dump(data, fw, ensure_ascii=False)



