import json
import os

def show():
    runtime = []

    path = 'archive_ygrcrvr'
    for file in os.listdir( path ) :
        file_path = os.path.join( path, file )
        with open( file_path, 'r', encoding = 'utf-8') as f :
            json_data = f.read()
            data = json.loads( json_data )

        for row in data :
            texte = row[ 'runtime' ]
            if texte :
                #texte = texte.replace(" min","")
                #texte = texte.replace(",","")
                #texte = int (texte)
                if texte not in runtime :
                    runtime.append( texte )

    runtime.sort()
    for i in range( len(runtime) ) :
        print( runtime[ i ] )
    print( len( runtime ) )
    print( type( texte ) )

show()