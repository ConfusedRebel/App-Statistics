import funciones as f

def datos_hip_unilateral(alpha, beta):
    alpha = alpha * 2
    beta = beta * 2
    return alpha, beta

def x_critico(unilateral, var , hip):
    '''Unilateral debe permitir 3 valores:
        -1 debe valer minimo tanto
        0 bilateral
        1 debe ser mayor
    Datos es un diccionario que contiene las variables necesarias para resolver el problema'''
    if(unilateral != 0):
        hip["alpha"] , hip["beta"] = datos_hip_unilateral(hip["alpha"], hip["beta"])
        hip["x_critico"] = f.x_critico(var, hip)
        if(unilateral == -1):
            x_critico = hip["x_critico"][0]
        else:
            x_critico = hip["x_critico"][1]
    else:
        x_critico = f.x_critico(var, hip)
    return x_critico

def s_critico(unilateral, var, hip):
    if(unilateral != 0):
            hip["alpha"] , hip["beta"] = datos_hip_unilateral(hip["alpha"], hip["beta"])
            hip["s_critico"] = f.s_critico(var, hip)
            if(unilateral == 1):
                s_critico = hip["s_critico"][1]
            else:
                s_critico = hip["s_critico"][0]
    else:
            hip["s_critico"] = f.s_critico(var, hip)
            s_critico = hip["s_critico"]
    return s_critico
