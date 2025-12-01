import json
import os

path = 'archive_ygrcrvr'
for file in os.listdir( path ) :
    file_path = os.path.join( path, file )
    with open( file_path, 'r', encoding = 'utf-8') as f :
        json_data = f.read()
        data = json.loads( json_data )

    for row in data :
        texte = str(row[ 'ratingCount' ])
        if texte :
            if "," in texte :
                row['ratingCount'] = int(texte.replace(",",""))
            elif "$" in texte :
                texte = texte.replace("$","")
                texte = texte.replace("M","")
                texte = float(texte)*1000000
                row['ratingCount'] = int(texte)
            else :
                row['ratingCount'] = int(texte)
    
    with open(file_path, "w", encoding="utf-8") as fw:
        json.dump(data, fw, ensure_ascii=False)


