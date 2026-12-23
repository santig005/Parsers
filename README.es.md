# Analizadores LL(1) y SLR(1)

[English version](README.md)

Programa de consola en C++ que recibe una gramática libre de contexto y construye dos analizadores para ella: uno descendente LL(1) y uno ascendente SLR(1). Muestra los pasos intermedios (conjuntos FIRST y FOLLOW, estados LR(0), tablas de análisis), señala el conflicto cuando la gramática no sirve para un método y verifica si unas cadenas pertenecen al lenguaje. No usa generadores de analizadores ni bibliotecas externas.

Trabajo académico de Santiago Gomez Alzate: proyecto final de un curso de lenguajes formales y compiladores, 2023.

## Una sesión real

[`examples/caso4.txt`](examples/caso4.txt) es una gramática de sumas y productos, seguida de las cadenas por verificar (el archivo tiene 13):

```
S[TF,]
T[IG,]
F[+S,^,]
G[*T,^,]
I[0,1,2,]
1+1
0+1*0*1*2+2*2+2
1+*2
```

Salida de `./parsers examples/caso4.txt`, sin los menús. `^` es la cadena vacía, ε:

```
First:
S ==>  | 0 | 1 | 2 | 
T ==>  | 0 | 1 | 2 | 
F ==>  | + | ^ | 
I ==>  | 0 | 1 | 2 | 
G ==>  | * | ^ | 

Follow:
S ==>  | $ | 
T ==>  | + | $ | 
F ==>  | $ | 
I ==>  | * | + | $ | 
G ==>  | + | $ | 

  |     +     |    *     |    0     |    1     |    2     |    $     |    
S   error() | error() |  S-> TF  |  S-> TF  |  S-> TF  | error() | 
------------------------------------------------------------------
T   error() | error() |  T-> IG  |  T-> IG  |  T-> IG  | error() | 
------------------------------------------------------------------
F    F-> +S  | error() | error() | error() | error() |  F-> ^  | 
------------------------------------------------------------------
I   error() | error() |  I-> 0  |  I-> 1  |  I-> 2  | error() | 
------------------------------------------------------------------
G    G-> ^  |  G-> *T  | error() | error() | error() |  G-> ^  | 
------------------------------------------------------------------
```

La tabla ascendente de [`examples/caso9.txt`](examples/caso9.txt), `S → aSb | (SS) | c`. `s2` desplaza y pasa al estado 2, `r3` reduce por la regla 3 y la columna `S` contiene los goto:

```
  |   a   |   b   |   (   |   )   |   c   |   $   |   S   |   
0 |  s2   |       |  s3   |       |  s4   |       |   1   |
1 |       |       |       |       |       |  acc  |       |
2 |  s2   |       |  s3   |       |  s4   |       |   5   |
3 |  s2   |       |  s3   |       |  s4   |       |   6   |
4 |  r3   |  r3   |  r3   |  r3   |  r3   |  r3   |       |
5 |       |  s7   |       |       |       |       |       |
6 |  s2   |       |  s3   |       |  s4   |       |   8   |
7 |  r1   |  r1   |  r1   |  r1   |  r1   |  r1   |       |
8 |       |       |       |  s9   |       |       |       |
9 |  r2   |  r2   |  r2   |  r2   |  r2   |  r2   |       |
```

Cuando dos producciones compiten por una casilla, el programa dice cuáles son y se detiene. Este es el resultado de LL(1) con `examples/caso3.txt`, donde las dos producciones de `S` empiezan por `T`:

```
Doble entrada en misma casilla dentro de parser
Cuando se intenta poner esta produccion: S->T en la casilla S,0
Se encuentra que ya esta la produccion S->T+S
No es LL1
```

## Compilar y ejecutar

Se necesita un compilador de C++14:

```bash
g++ -std=c++14 -O2 main.cpp -o parsers
./parsers examples/caso4.txt
```

O con CMake 3.12 o posterior:

```bash
cmake -S . -B build
cmake --build build
./build/parsers examples/caso4.txt
```

Sin argumentos abre `examples/caso4.txt`, relativo al directorio actual. Los menús:

| Menú | Opciones |
|---|---|
| `1` Top-down | `1` FIRST y FOLLOW, `2` FIRST de una cadena cualquiera, `3` tabla LL(1), `4` verificar las cadenas del archivo |
| `2` Bottom-up | `1` estados LR(0), `2` tabla SLR(1), `3` verificar las cadenas del archivo |

Con `0` se regresa y con `-1` se sale.

## Archivos de gramática

Una línea por cada no terminal, `N[P1,P2,...,]`, con una coma después de cada producción, incluida la última. La primera línea define el símbolo inicial. Las demás líneas son las cadenas por verificar; una línea vacía es la cadena vacía.

- Cada símbolo es un solo carácter. Las mayúsculas son no terminales; todo lo demás es terminal.
- `^` es ε. `[`, `]`, `,` y `$` están reservados.

`S → aSb | c` con dos cadenas por verificar queda así:

```
S[aSb,c,]
aacbb
acbb
```

## Cómo funciona

1. **FIRST y FOLLOW.** FIRST(X) es el conjunto de terminales que pueden iniciar una cadena derivada de X, más ε si X puede derivar la cadena vacía. FOLLOW(X) es el conjunto de terminales que pueden aparecer justo después de X, más `$` para el fin de la entrada.
2. **LL(1).** La producción `A → α` va en la casilla `[A, t]` para cada `t` de FIRST(α) y, si α puede derivar ε, para cada `t` de FOLLOW(A). Si dos producciones caen en la misma casilla, la gramática no es LL(1).
3. **SLR(1).** El programa agrega un nuevo símbolo inicial, construye los estados LR(0) con clausura y goto, y reduce `A → α` solo con los terminales de FOLLOW(A). Un conflicto desplazar/reducir o reducir/reducir indica que la gramática no es SLR(1).

Relación entre las clases: toda gramática LL(1) es también LR(1), y lo mismo vale para toda gramática SLR(1). Sin embargo, el programa no construye un analizador LR(1), y ser LL(1) no implica ser SLR(1): `caso11` es LL(1) pero no SLR(1), y `caso3` es lo contrario. Por eso, «no es SLR(1)» no significa «no es LR(1)».

## Ejemplos y pruebas

| Archivo | Qué muestra | LL(1) | SLR(1) |
|---|---|---|---|
| `caso1` | Ambigua: `S → ASAB`, donde `S` y `A` pueden ser vacíos | no | no |
| `caso2` | Un lenguaje finito, sin recursión | sí | sí |
| `caso3` | Sumas y productos; las alternativas comparten prefijo | no | sí |
| `caso4` | El lenguaje de `caso3`, factorizado por la izquierda | sí | sí |
| `caso5` | Ambigua: `S → S+S \| S*S` sin precedencia | no | no |
| `caso6` | Sin recursión por la izquierda, pero todavía ambigua (`0+1+2` tiene dos árboles) | no | no |
| `caso7` | Un ciclo: `S → A → B → S` | no | no |
| `caso8` | Una `r` opcional a cada lado de una estructura anidada | sí | sí |
| `caso9` | Parejas anidadas, `aSb` y `(SS)` | sí | sí |
| `caso10` | Solo la cadena vacía | sí | sí |
| `caso11` | LL(1) pero no SLR(1): dos producciones ε con el mismo FOLLOW | sí | no |
| `caso12` | Recursión por la izquierda con ε: `S → Sc \| ε` | no | sí |
| `caso13` | Recursión por la izquierda a través de otro no terminal: `S → AAa \| c`, `A → S` | no | sí |
| `gramatica` | Aritmética con paréntesis | sí | sí |

Un script de Python 3 (solo biblioteca estándar) los pasa todos por los dos analizadores. Compara los veredictos, cada cadena aceptada o rechazada y algunos conjuntos FIRST/FOLLOW con valores deducidos de las gramáticas:

```bash
python3 tests/run_examples.py ./parsers     # o: ctest --test-dir build
```

GitHub Actions ejecuta estos comandos de compilación y prueba en Linux.

## Limitaciones

- Los archivos de gramática no se validan. Si falta la coma final, el programa falla, y también puede fallar si un no terminal no tiene producciones. Todas las producciones de un no terminal deben ir en una sola línea.
- Un conflicto termina el programa; para probar el otro analizador hay que ejecutarlo de nuevo.
- Los resultados de las cadenas salen en el orden del archivo, sin repetir cada cadena.
- En la opción «First de una cadena», `0` significa «regresar», así que no se puede consultar la cadena `0`.
- Reconoce cadenas; no construye el árbol de derivación.

## Estructura

```
main.cpp                 todo el programa
examples/                gramáticas con cadenas por verificar
tests/run_examples.py    prueba de regresión
.github/workflows/ci.yml compilación y pruebas en Linux
```
