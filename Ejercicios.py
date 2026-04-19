import planteo_hipotesis

#print("######################!!! EJERCICIO 10, Tema 1 !!!######################")
variables = {
    "media": 11.2,
    "desvio": 1.3,
    "muestra": 10,
    "poblacion": 0,
    "desvio_si": True

}

hipotesis = {
        "x_critico" : [],
        "media_alpha" : 11.2,
        "alpha" : 0.05,
        "media_beta" : int,
        "beta" : 0,
}
# print(planteo_hipotesis.hipotesis_media( -1, variables, hipotesis))


# print("######################!!! EJERCICIO 12, Tema 2 !!!######################")
variables = {
    "media": 0,
    "desvio": 0,
    "muestra": 10,
    "poblacion": 0,
    "desvio_si": True

}

hipotesis = {
        "x_critico" : [],
        "s_critco": [],
        "alpha" : 0.05,
        "media_alpha" : 11.2,
        "desvio_alpha" : 5,
        "beta" : 0,
        "media_beta" : int,
        "desvio_beta": int,
}
# print(planteo_hipotesis.hipotesis_desvio( -1, variables, hipotesis))

#print("######################!!! EJERCICIO 16, Tema 2 !!!######################")
variables = {
    "media": 0,
    "desvio": 0,
    "muestra": 10,
    "poblacion": 0,
    "desvio_si": True

}

hipotesis = {
        "x_critico" : [],
        "s_critco": [],
        "alpha" : 0.05,
        "media_alpha" : 11.2,
        "desvio_alpha" : 5,
        "beta" : 0,
        "media_beta" : int,
        "desvio_beta": int,
}
print(planteo_hipotesis.hipotesis_desvio( -1, variables, hipotesis))

