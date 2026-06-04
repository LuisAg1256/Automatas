import xml.etree.ElementTree as ET

def analizador_universal(ruta_jflap, ruta_codigo):
    # Parseamos el archivo JFLAP del código XML a código que pueda entender python 
    raiz = ET.parse(ruta_jflap).getroot()
    
    # Buscamos el estado inicial q0 iterando las etiquetas state
    inicial = next(e.get('id') for e in raiz.findall('.//state') if e.find('initial') is not None)

    #  guardamos los estados finales con el nombre que le pusimos en JFLAP
    # Asi no quemamos los nombres de los tokens en un diccionario estatico
    finales = {e.get('id'): e.get('name') for e in raiz.findall('.//state') if e.find('final') is not None}
    
    # Armamos las transiciones, donde le daremos la dirección que seguirá el código es decir de donde sale, que lee y a donde va)
    transiciones = {}
    for t in raiz.findall('.//transition'):
        origen = t.find('from').text
        # Si el read esta vacio le ponemos "", sino tomamos el texto
        transiciones.setdefault(origen, []).append((t.find('read').text or "", t.find('to').text))

    # Leemos el archivo de texto con el codigo a evaluar
    with open(ruta_codigo, 'r') as f: 
        txt = f.read()
    
    # Variables de control pa empezar a recorrer
    estado = inicial
    lexema = ""
    i = 0
    
    print(f"\n--- Analizando con {ruta_jflap} ---")
    
    while i < len(txt):
        c = txt[i]
        
        # Si es un espacio y no estamos armando nada, lo ignoramos y seguimos
        if c.isspace() and estado == inicial: 
            i += 1
            continue
        
        valido = False
        
        # Verificamos si el caracter actual tiene un camino valido en el automata
        for cond, dest in transiciones.get(estado, []):
            # Validamos transiciones exactas o las expresiones regulares basicas que puse en JFLAP
            if cond == c or (cond == "[a-z]" and c.islower()) or (cond == "[0-9]" and c.isdigit()):
                estado = dest
                lexema += c
                valido = True
                i += 1
                break
        
        # Si ya no hay a donde ir, toca ver si formamos un token
        if not valido:
            if estado in finales:
                # Si terminamos en un estado final, Imprimimos el token
                print(f"Token: {finales[estado].ljust(18)} | Lexema: {lexema}")
                
                # Reiniciamos todo para el siguiente token (no sumamos 'i' para no saltarnos la letra actual)
                estado = inicial
                lexema = ""
            else:
                # Pa que no se cuelgue en un bucle infinito si meten un caracter raro
                print(f"ERROR LEXICO: No se reconoce el caracter '{c}'")
                i += 1
                estado = inicial
                lexema = ""

    # Acaso el archivo termina y nos quedo un ultimo token cargado en memoria
    if estado in finales: 
        print(f"Token: {finales[estado].ljust(18)} | Lexema: {lexema}")
if __name__ == "__main__":
    analizador_universal("automata1.jff", "codigo1.txt")