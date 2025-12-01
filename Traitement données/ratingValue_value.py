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
            texte = row[ 'ratingValue' ]
            if texte :
                if texte not in ratingValue :
                    ratingValue.append( row[ 'ratingValue' ] )

    ratingValue.sort()
    for i in range( len(ratingValue) ) :
        print( ratingValue[ i ] )
    print( len( ratingValue ) )
    print( type( texte ) )

show()