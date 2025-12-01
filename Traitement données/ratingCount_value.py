import json
import os

def show():
    ratingValue = []

    path = 'archive_ygrcrvr'
    for file in os.listdir( path ) :
        file_path = os.path.join( path, file )
        with open( file_path, 'r', encoding = 'utf-8') as f :
            json_data = f.read()
            data = json.loads( json_data )

        for row in data :
            texte = row[ 'ratingCount' ]
            if texte :
                if texte not in ratingValue :
                    #if "$" in texte :
                        #texte = texte.replace("$","")
                        #texte = texte.replace("M","")
                        #texte = float(texte)*1000000
                        #texte = int(texte)
                    ratingValue.append( texte )

    ratingValue.sort(reverse = True)
    for i in range( len(ratingValue) ) :
        print( ratingValue[ i ] )
    print( len( ratingValue ) )
    print( type( texte ) )

show()