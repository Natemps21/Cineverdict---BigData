import json
import os

def show():
    year = []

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
                if texte not in year :
                    year.append( texte )

    year.sort()
    for i in range( len(year) ) :
        print( year[ i ] )
    print( len( year ) )

show()