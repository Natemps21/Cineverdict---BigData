import json
import os

def show():
    genre = []

    path = 'archive_ygrcrvr'
    for file in os.listdir( path ) :
        file_path = os.path.join( path, file )
        with open( file_path, 'r', encoding = 'utf-8') as f :
            json_data = f.read()
            data = json.loads( json_data )

        for row in data :
            for i in range( len( row[ 'genre' ] ) ):
                texte = str( row[ 'genre' ][ i ] )

                if texte :
                    if texte not in genre :
                        genre.append( row[ 'genre' ][i] )

    genre.sort()
    for i in range( len(genre) ) :
        print( genre[ i ] )
    print( len( genre ) )

show()