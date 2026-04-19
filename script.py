import funciones as f
import planteo_hipotesis as ph
#TODO Estimación
#TODO Estimación en finitas
#TODO Estimación de la varianza Poblacional(Clase 6)
#TODO Estimación del Desvio Estandar(Clase 6)
#TODO Ecuación de Garcia(Clase 6)
#Nunca se conoce la media de la población, por lo tanto vamos a trabajar con x raya y no mu

variables = {
    "media": 0,
    "desvio": 0,
    "muestra": 0,
    "poblacion": 0,
    "desvio_si": False,
}

hipotesis = {
    "x_critico" : [],
    "s_critco": [],
    "alpha" : 0,
    "media_alpha" : 0,
    "desvio_alpha" : 0,
    "beta" : 0,
    "media_beta" : 0,
    "desvio_beta": 0,
}


while(True):
    variables["media"] = int(input("Ingresa la media: "))
    variables["desvio"] = int(input("Ingresa la desvio: "))
    variables["muestra"] = int(input("Ingresa la muestra: "))
    variables["poblacion"] = int(input("Ingresa la poblacion: "))
    variables["desvio_si"] = bool(input("El desvio es dato?: "))


    hipotesis["x_critico"] = input("X_Critico? ")
    hipotesis["s_critico"] = input("S_Critico? ")

    hipotesis["alpha"] = int(input("alpha? "))
    hipotesis["media_alpha"] = int(input("Media_ Alpha?"))
    hipotesis["desvio_alpha"] = int(input("desvio alpha?"))

    hipotesis["beta"] = int(input("beta? "))
    hipotesis["media_beta"] = int(input("media beta? "))
    hipotesis["desvio_beta"] = int(input("media_ Beta? "))

    print("Los datos ingresados quedaron de la siguiente forma")

    print(f"{variables = }")

    print(f"{hipotesis = }")

    calculo = input("Se esta calculando una variable(0) o se esta tomando una decision(1, planteo de hipotesis)")

    if(calculo == 0):
        c = input("Que se quiere calcular: \n 1) media(x_raya) \n 2) desvio(s) \n 3) muestra \n 4) poblacion \n 5) algo mas")
        if (c == 1):
            print(f"{f.x_critico_alpha(variables, hipotesis) = }")
        elif (c==2):
            print(f"{f.s_critico_alpha = }")
        elif (c==3):
            error = int(input("Cuanto vale el error"))
            print(f"{f.muestra_alpha_beta(hipotesis, error, variables) = }")
        elif (c==4):
            print("Falta armar esta cosa")
        elif (c==5):
            print("Wacho no se que mas poner")
    else:
        tipo = int(input("Estamos buscando mayor(1), menor(-1) o bilateral(0)"))
        if(hipotesis["media_alpha"] != []):
            print(ph.hipotesis_media(tipo, variables, hipotesis))
            print("Se quiere reducir el error?")
        elif(hipotesis["desvio_alpha"] != []):
            print(ph.hipotesis_desvio(tipo, variables, hipotesis))
            print("Se quiere reducir el error?")
        else:
            print("GIL")
