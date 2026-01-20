# -*- coding: utf-8 -*-
"""
Created on Wed May 21 18:14:30 2025

@author: mkirt
"""

# ------------------------------- Importations modules ---------------------------

import numpy as np
import matplotlib.pyplot as plt
from scipy.io.wavfile import read

# ------------------------- Signal enregistré de Perseverance --------------------

# ------------------------------------ Importation -------------------------------

audio_pers = 'C:/Users/mkirt/Downloads/Persev_cut.wav.wav'
fs, data = read(audio_pers)
# renvoie fréquence d'échantillonnage et les échantillons du signal dans un tableau data
# La FFT ne se fait que sur des signaux mono et non stéréo
# Si le fichier est stéréo, il faut choisir un canal
if len(data.shape)==2:		# S’il y a 2 canaux
    print('Stereo')
elif len(data.shape)==1: 	#S’il n’y en a qu’un
    print('Mono')
print(type(data))	# Renvoie normalement un type ‘array’

# ------------------------------------ Fréquence max -----------------------------

signal = data[:, 0]
#canal 1 = canal gauche -> mono
L = []
for k in range(100000): # On prend uniquement la 1re seconde du son
    L.append(signal[k])
signal = L
#fs = len(signal)
temps = np.linspace(0,1,len(signal))
T_f = abs(np.fft.fft(signal)) 
freq = abs(np.fft.fftfreq(len(signal),1/fs)) #Fréquences positives
freq_sign = []
"""
for i in range(len(T_f)) :
    if T_f[i] > fs :
        freq_sign.append(freq[i])
        fmax = max(freq_sign)
"""
fmax = freq[np.argmax(T_f)]
print('La fréquence maximale est :',fmax,'Hz')


plt.figure(figsize=(50, 10))
plt.plot(freq, T_f, label="Spectre")
#plt.axvline(fmax, color="red", linestyle="--", label=f"fmax ≈ {fmax:.1f} Hz")
plt.plot(fmax, max(T_f), 'rx', markersize=10, label=f"fmax ≈ {fmax:.1f} Hz")
plt.title("Spectre en fréquences du signal")
plt.xlabel("Fréquence (Hz)")
plt.ylabel("Amplitude")
plt.legend()
plt.grid()
plt.show()


# ------------------------------------ Échantillonnage ---------------------------

f_ech = int(2*fmax)
      # On suppose f_ech entière
signal_ech = [0 for i in range(f_ech)]
i = 0
for i in range (f_ech):
    signal_ech[i] = signal[i*int(fs/f_ech)]
# On trouve le "i*int(fs/f_ech)" par produit en croix en imaginant l'intervalle [0,1] divisé par les deux échantillonnages
    i += 1
tmax = (f_ech-1)/fs*int(fs/f_ech)
t_ech = np.linspace(0, tmax, len(signal_ech))

#print('temps :',len(temps))
#print('signal :',len(signal))
#print('t_ech :',len(t_ech))
#print('signal_ech :',len(signal_ech))

plt.figure(figsize=(40, 5))
plt.plot(temps,signal,'r')
plt.plot(t_ech,signal_ech,'+')
plt.title("Échantillonnage sur 1 seconde")
plt.show()
#print(signal_ech)

# ----------------------------------- Modulation ---------------------------------

# -------------------------------------- CAN -------------------------------------

bits = []  # on crée une liste vide
for val in signal_ech:  # on parcourt chaque valeur du signal échantillonné
    if val > 0:
        bits.append(1)  # si positif, on code en 1
    else:
        bits.append(0)  # sinon (zéro ou négatif), on code en 0
#print(bits)


bit_rate = len(bits) # Taux de bits en bits par seconde (bps) => on se limite ici à 1 seconde, donc on veut
#tous les échantillons
freq_port = 10000  # Fréquence de la porteuse en Hz
samples_per_bit = 100  # nb d'échantillons par bit
sampling_rate = bit_rate * samples_per_bit # Taux d’échantillonnage de la modulation

# Durée totale du signal
duration = 1 #sec

# Génération de l'échelle de temps
N = int(sampling_rate * duration)    # Nombre total d’échantillons de sortie
t = np.linspace(0, duration, N)

# Initialisation du signal modulé
bpsk_signal = np.zeros(N)

# Bits d'entrée
plt.figure(figsize=(50, 15))
bit_time = np.linspace(0, duration, len(bits))
#plt.stem(bit_time, bits, basefmt="C0")
markerline, stemlines, baseline = plt.stem(bit_time, bits, basefmt="C4")
plt.setp(stemlines, linewidth=6)  # Épaisseur des traits verticaux
plt.setp(markerline, markersize=6)  # Taille des points
plt.title("Bits d'entrée")
plt.xlabel("Temps (s)")
plt.ylabel("Valeur")
plt.ylim(-0.5, 1.5)
plt.grid(True)

# Modulation BPSK
for i in range(len(bits)):
    bit = bits[i]
    if bit == 0 : #si le bit vaut 0, il faut mettre pi
        phase = np.pi 
    else :
        phase = 0
    t_bit = t[i * samples_per_bit : (i + 1) * samples_per_bit]
    porteuse = np.cos(2 * np.pi * freq_port * t_bit + phase)
    bpsk_signal[i * samples_per_bit : (i + 1) * samples_per_bit] = porteuse

"""
# Affichage des bits d'entrée
plt.figure(figsize=(100, 15))
bit_time = np.linspace(0, duration, len(bits))
plt.stem(bit_time, bits, basefmt="C0")
plt.title("Bits d'entrée")
plt.xlabel("Temps (s)")
plt.ylabel("Valeur")
plt.ylim(-0.5, 1.5)
plt.grid(True)

# Affichage du signal modulé BPSK
plt.figure(figsize=(150, 15))
plt.plot(np.linspace(0, duration, len(bpsk_signal)), bpsk_signal)
plt.title("Signal modulé (BPSK)")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)

plt.tight_layout()
plt.show()
"""
plt.figure(figsize=(15, 4))
plt.plot(t, bpsk_signal)
plt.title("Zoom sur le signal BPSK (quelques bits)")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.show()


# ---------------------------------- Démodulation --------------------------------
"""
bits_recus = []
for k in range(len(bits)):
    segment = bpsk_signal[k * N : (k + 1) * N]
    ref_porteuse = np.cos(2 * np.pi * fs * t_bit)  # sans déphasage
    produit = segment * ref_porteuse
    moyenne = np.mean(produit)
    if moyenne > 0:
        bits_recus.append(1)
    else:
        bits_recus.append(0)
"""
bits_recus = []

for i in range(len(bits)):
    t_bit = t[i * samples_per_bit : (i + 1) * samples_per_bit]
    segment = bpsk_signal[i * samples_per_bit : (i + 1) * samples_per_bit]
    ref_porteuse = np.cos(2 * np.pi * freq_port * t_bit)  # onde sans déphasage
    produit = segment * ref_porteuse
    moyenne = np.mean(produit)
    if moyenne > 0:
        bits_recus.append(1)
    else :
        bits_recus.append(0)

#print("Bits transmis :  ", bits)
#print("Bits reçus     : ", bits_recus)

# On reconstruit un signal analogique simple à partir des bits reçus

signal_ech_norm = (signal_ech - np.min(signal_ech)) / (np.max(signal_ech) - np.min(signal_ech))
signal_demodule = bits_recus
t_demodule = t_ech  # Même nombre de points, même durée
plt.figure(figsize=(12, 5))
plt.plot(t_ech, signal_ech_norm, label="Signal de départ (normalisé)", color='blue')
plt.step(t_demodule, signal_demodule, where='mid', linestyle='--', label="Signal démodulé", color='orange')
plt.title("Comparaison entre signal d'origine et signal démodulé")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude normalisée")
plt.legend()
plt.grid(True)
plt.show()


# ------------------------------- Reconstruction du signal ------------------------


# Interpolation sinus cardinal

"""
On utilise la méthode d'interpolation à l'aide de sinus cardinaux
Étant donné le nombre important de valeurs à la fois dans le signal échantillonné et dans le signal de départ, la reconstruction totale du son n'est pas possible en pratique sur l'ordinateur du lycée (6000x500000 itérations nécéssaires...)
On applique donc la recontruction du signal sur moins de points.
-> Pas terminé au bout de +2h...à recommencer avec 50000 points en reconstruction au lieu de 500000.
Je me suis rendue compte que je pouvais faire le calcul vectoriellement, ce qui est BEAUCOUP plus rapide...
"""
t_rec = np.linspace(0,1,10000)
signal_rec = np.zeros_like(t_rec)
for k in range(len(signal_ech)):
    signal_rec += signal_ech[k]*np.sinc((t_rec-t_ech[k])*f_ech)

"""plt.plot(t_rec,signal_rec,'g')
plt.scatter(t_ech,signal_ech,linewidth = 1.5)
plt.show()"""

plt.figure(figsize=(12, 5))
plt.plot(t_rec, signal_rec, 'blue', label="Signal reconstruit")
#plt.plot(t_ech, signal_ech, 'yo', markersize=4, label="Échantillons")
plt.plot(temps,signal,'r', label='Signal de départ')
plt.title("Reconstruction du signal par interpolation sinc")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.legend()
plt.grid(True)
plt.show()



"""

#Transformée inverse :
from numpy.fft import fft,ifft
Te = 1/f_ech
N = int(f_ech)
def zeros(L): # Fonction qui ajoutera un bloc de zéros centré en f_ech/2 à la tfd
    Np = len(L)
    return np.concatenate((L[0:Np//2],np.zeros(Np),L[Np//2:Np]))

Te = 1/fs
N = fs
t_ech = np.arange(N)*Te
t_cont = np.linspace(0,(N-1)*Te,3000)
signal_rec = np.zeros_like(t_cont)
for k in range(N):
    signal_rec += signal_ech[k]*np.sinc((t_cont-t_ech[k])/Te)
plt.plot(t_cont,signal_rec,'b')
plt.plot(t_ech,signal_ech,'+','r')
plt.show()

"""
