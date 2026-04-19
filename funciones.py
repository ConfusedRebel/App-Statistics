from scipy.stats import norm , t, chi2
import pandas as pd
import math

#TODO formula de garcia
#TODO Beta de media
#TODO REVISAR CON EJERCICIOS

def factor_correccion(poblacion , muestra):
    factor_correccion = math.sqrt((poblacion-  muestra) / poblacion)
    return factor_correccion

def ecuacion_garcia(alpha, A, B):
    r3rt = math.cbrt(B/A)
    a = norm.interval(1 - alpha/2)[0] * (r3rt + 1) / (2 * (r3rt - 1))
    gl = 2 / 9 * (a + math.sqrt(a**2 + 1)**2)
    n = gl + 1
    return n

def x_critico(var, hip):
    #Como la formula esta echa para calculo bilateral no hace falta dividir alpha sobre 2, solamente seleccionar el lado correcto
    #DIvide en caso de que se conozca la media o no se conozca
    if (var["desvio_si"]):
        #Si no se conoce se utiliza la normal(z), tener en cuenta que como la ecuación se hace bilateral por defecto no hace falta que se divida en 2
        print("Desvio Conocido")
        error = norm.interval(1 - hip["alpha"])
        print(f"normal con riesgo : {1 - hip["alpha"]} = {error[1]}")

    else:
        #Desvio desconocido, se utiliza la t de studen con los grados de libertad
        print("Desvio No Conocido")
        error= t.interval(1 - hip["alpha"], df = var["muestra "]- 1)
        print(f"T de Student con riesgo: {1 - hip["alpha"]} y grado de libertad: {var["muestra "]- 1} = {error[1]}")

    dm = var["desvio"]/ math.sqrt(var["muestra"])
    print(f"Multiplico por {var["desvio"]} / raiz({var["muestra"]}) = {dm}")
    error = [ i * dm for i in error]


    if (var["poblacion"]> 0):
        #Como se altero el valor -1 de la poblacion se asume que es finita por lo que se debe agregar el factor de corrección al error
        print("Se considera poblacion finita")
        factor_de_correccion = factor_correccion(var["poblacion"], var["muestra"])
        error = [ i * factor_de_correccion for i in error]
    else:
        print("Se considera población infinita")

    error = [ i + var["media"]for i in error]
    return error

def muestra( var, hip):
    #Primero defino si conzco alpha y beta o solo alpha
    #Luego defino si conozco el desvio estandar
    if( var["beta"] > 0):
        print("Conozco beta")
        n = math.ceil((norm.interval(1 - var["alpha"])[0] + norm.interval(1 - var["beta"])[0]) * var["desvio"] / (hip["media_beta"] - hip["media_alpha"])** 2)
    else:
        if (var["desvio_si"]):
            #Como lo conozco utilizo normal
            print("Conozco desvio")
            n =  math.ceil((norm.interval(1 - var["alpha"])[0] * var["desvio"] / var["error"] **2))
        else:
            #Como no lo conozco debo usar una formula iterativa
            print("No conozco desvio")
            grado_libertad = 100
            n = math.ceil((t.interval(1 - var["alpha"], df = grado_libertad)[0] * var["desvio"] / var["error"]) ** 2)
            while (n != grado_libertad + 1):
                print(n)
                grado_libertad = n - 1
                n = math.ceil((t.interval(1 - var["alpha"], df = grado_libertad)[0] * var["desvio"] / ["error"]) ** 2)

    #Defino si la poblacion es finita o no
    if(var["poblacion"] > 0):
        #Poblacion finita se aplica factor de correción
        print("Poblacion finita")
        n = math.ceil( var["poblacion"] * n / (var["poblacion"] + n))
    else:
        print("Poblacion infinita")

    return n

def beta(var, hip):
    if(hip["media_beta"] > 0):
       vi= hip["media_beta"]
    else:
       vi= hip["desvio_beta"]
    beta = norm.cdf((var["x_critico "] - vi)/var["desvio"]/math.sqrt(var["muestra"]))
    return beta

def beta_bilateral(LSC, LIC, valor_incorrecto, desvio, muestra):
    beta = beta(LSC, valor_incorrecto, var["desvio"], muestra) - beta(LIC , valor_incorrecto, desvio, muestra)
    return beta


def s_critico(var, hip):
    grado_libertad = var["muestra"] - 1
    varianza = (chi2.interval( 1 - hip["alpha"], df = grado_libertad))
    dm = var["desvio"]**2/grado_libertad
    varianza = [ i * dm for i in varianza ]
    s_critico = [ math.sqrt(i)  for i in varianza ]
    return s_critico


