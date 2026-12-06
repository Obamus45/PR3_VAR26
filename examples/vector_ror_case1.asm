; Этап 5 (Пример 1): поэлементный циклический сдвиг вправо двух векторов длины 6
; Вектор A (300..305): [64, 128, 256, 511, 320, 48]
; Вектор B (310..315): [2, 3, 4, 0, 6, 4]
; Новый вектор C (320..325): [16, 16, 16, 511, 5, 3]

; Заполнение вектора A по адресам 300..305
ldc r1, 300
ldc r4, 64
stm r1, 0, r4
ldc r4, 128
stm r1, 1, r4
ldc r4, 256
stm r1, 2, r4
ldc r4, 511
stm r1, 3, r4
ldc r4, 320
stm r1, 4, r4
ldc r4, 48
stm r1, 5, r4

; Заполнение вектора B по адресам 310..315
ldc r2, 310
ldc r4, 2
stm r2, 0, r4
ldc r4, 3
stm r2, 1, r4
ldc r4, 4
stm r2, 2, r4
ldc r4, 0
stm r2, 3, r4
ldc r4, 6
stm r2, 4, r4
ldc r4, 4
stm r2, 5, r4

; Поэлементное вычисление C[i] = ROR(A[i], B[i]) в новый вектор 320..325
ldc r3, 320
ldm r4, 300
ldm r5, 310
ror r4, r5
stm r3, 0, r4

ldm r4, 301
ldm r5, 311
ror r4, r5
stm r3, 1, r4

ldm r4, 302
ldm r5, 312
ror r4, r5
stm r3, 2, r4

ldm r4, 303
ldm r5, 313
ror r4, r5
stm r3, 3, r4

ldm r4, 304
ldm r5, 314
ror r4, r5
stm r3, 4, r4

ldm r4, 305
ldm r5, 315
ror r4, r5
stm r3, 5, r4
