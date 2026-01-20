
# ------------------------------- Importations modules ---------------------------

import numpy as np
import matplotlib.pyplot as plt
from scipy.io.wavfile import read

# ------------------------- Signal enregistré de Perseverance --------------------

# ------------------------------------ Importation -------------------------------


audio_pers = 'C:/Users/mkirt/Downloads/Persev_cut.wav.wav'
fs, data = read(audio_pers)
# renvoie fréquence d'échantillonnage et les échantillons du signal dans un tableau data
print(f"Fréquence d'échantillonnage originale: {fs} Hz")

# La FFT ne se fait que sur des signaux mono et non stéréo
# Si le fichier est stéréo, il faut choisir un canal
if len(data.shape) == 2:
    print('Stereo - Sélection du canal gauche')
    signal = data[:, 0]
elif len(data.shape) == 1:
    print('Mono')
    signal = data
#signal = data[:, 0]
#canal 1 = canal gauche -> mono
   
# ------------------------------------ Fréquence max -----------------------------

L = []
for k in range(100000):
    L.append(signal[k])
signal = L

temps = np.linspace(0, 1, len(signal))
T_f = np.abs(np.fft.fft(signal))
freq = np.abs(np.fft.fftfreq(len(signal),1/fs))
fmax = freq[np.argmax(T_f)]
print('La fréquence maximale est :',fmax,'Hz')

plt.figure(figsize=(12, 6))
plt.plot(freq, T_f, label="Spectre")
#plt.axvline(fmax, color="red", linestyle="--", label=f"fmax ≈ {fmax:.1f} Hz")
plt.plot(fmax, max(T_f), 'rx', markersize=10, label=f"fmax ≈ {fmax:.1f} Hz")
plt.title("Spectre en fréquences du signal")
plt.xlabel("Fréquence (Hz)")
plt.ylabel("Amplitude")
plt.xlim(0, 1000)  # Zoom sur les basses fréquences
plt.legend()
plt.grid(True)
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
t_ech = np.linspace(0,tmax,len(signal_ech))

plt.figure(figsize=(50, 5))
#plt.subplot(3, 1, 1)
plt.plot(temps,signal,'r')
#plt.scatter(t_ech,signal_ech, s=700, c='blue',edgecolors='black', linewidths=1.5, marker='+', 
            #label='Échantillons', zorder=2)
plt.plot(t_ech,signal_ech,'+')
plt.title("Échantillonnage sur 1 seconde")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.show()

#print(signal_ech)

plt.figure(figsize=(15, 4))
plt.plot(temps[:600], signal[:600])
plt.plot(t_ech[:5],signal_ech[:5],'+')
#plt.scatter(t_ech[:5],signal_ech[:5], s=700, c='red',edgecolors='black', linewidths=1.5, marker='+', 
    #label='Échantillons', zorder=2)
plt.title("Zoom sur le signal de départ")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.show()

# ----------------------------------- Modulation ---------------------------------

# ----------------------------- CAN (Quantification) -----------------------------


signal_min, signal_max = np.min(signal_ech), np.max(signal_ech)
# Normalisation du signal échantillonné
signal_norm = (signal_ech - signal_min) / (signal_max - signal_min) # prend des valeurs entre 0 et 1
# Quantification 8 bits (0 à 255)
signal_quant = np.round(signal_norm * 255).astype(np.uint8) 
# np.round : prend des valeurs arrondies à l'entier supérieur, et c'est un tableau
# chaque valeur occupe 1 octet

# ------------------------- Visualisation du signal quantifié --------------------

# Dé-normalisation vers l'échelle du signal original (pour affichage)
signal_quant_affiche = (signal_quant / 255) * (np.max(signal_ech) - np.min(signal_ech)) + np.min(signal_ech)

# Affichage signal normalisé
plt.plot(figsize=(15, 5))
plt.plot(t_ech, signal_norm, label="Signal normalisé" )
plt.show()

#Affichage du signal quantifié
plt.plot(figzise=(16,5))
plt.step(t_ech[:20], signal_quant[:20])


# Affichage du signal original vs signal quantifié
plt.figure(figsize=(15, 5))
plt.step(t_ech, signal_quant_affiche, where='mid', label="Signal quantifié (8 bits)", color='red')
plt.plot(t_ech, signal_ech, label="Signal échantillonné", color='blue')
plt.title("Signal échantillonné vs Signal quantifié")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.legend()
plt.grid(True)
plt.show()

# Zoom 
plt.figure(figsize=(12, 5))
plt.step(t_ech[:50], signal_quant_affiche[:50], where='mid', label="Signal quantifié (8 bits)", color='red')
plt.plot(t_ech[:50], signal_ech[:50], label="Signal échantillonné", color='blue')
plt.scatter(t_ech[:50],signal_ech[:50], s=20, c='black',edgecolors='black', linewidths=1, marker='o', 
    label='Échantillons', zorder=2)
plt.title("Zoom : Signal échantillonné vs quantifié")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.legend()
plt.grid(True)
plt.show()


# --------------------------------- Encodage binaire -------------------------------

bits = []
ech_par_bit = 200

for val in signal_quant:
    binaire = format(val, '08b') #Conversion de chaque valeur en une chaîne binaire sur 8 bits
    for bit in binaire:
        bits.append(int(bit))  # ajoute chaque bit un par un dans la liste

signal_bits = []
for i in range(len(bits)):
    for j in range(ech_par_bit):
        signal_bits.append(bits[i])
t_bit = np.linspace(0, len(bits), len(signal_bits), endpoint=False)

# Affichage du signal binaire
plt.figure(figsize=(12, 2))
plt.plot(t_bit[:1000], signal_bits[:1000], drawstyle='steps-post')
plt.title("Signal binaire encodé (0/1)")
plt.xlabel("Temps (bit)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.show()

# --------------------------------- Modulation BPSK ----- --------------------------

N = len(bits)
duree = N/1000  # 1 bit = 0.001 seconde
samples_per_bit = 100
t = np.linspace(0, duree, N * samples_per_bit)
freq_port = 600
# 44140 Hz : Fréquence de la porteuse utilisée dans les télécommunications spatiales
# Pour mieux visualiser les sauts de phase, on descend à 600 Hz
bpsk_signal = np.zeros(N * samples_per_bit)

# Modulation BPSK
for i, bit in enumerate(bits):
        if bit == 0 : #si le bit vaut 0, il faut mettre pi
            phase = np.pi 
        else :
            phase = 0
        t_bits = np.linspace(0, 1/1000, samples_per_bit) # 1 bit = 0.001 seconde
        porteuse = np.sin(2 * np.pi * freq_port * t_bits + phase)
        bpsk_signal[i * samples_per_bit : (i + 1) * samples_per_bit] = porteuse
bit_time = np.linspace(0, duree, len(bits))

# Affichage des bits d'entrée

plt.figure(figsize=(15, 4))
#plt.plot(bit_time[:5], bits[:5])
plt.stem(bit_time[:50], bits[:50], basefmt="C0")
plt.title("Zoom sur quelques bits")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.show()

# Affichage du signal modulé BPSK

plt.figure(figsize=(15, 4))
plt.plot(t[:5000], bpsk_signal[:5000])
plt.title("Zoom sur le signal BPSK (quelques bits)")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.show()


# ---------------------------------- Démodulation --------------------------------

bits_demodules = []

for k in range(len(bits)):
    # Portion de temps associée au bit k 
    t_segment = np.linspace(0, 1/1000, samples_per_bit) # 1 bit dure 0.001 seconde

    # Portion du signal BPSK associée au bit k
    segment = bpsk_signal[k * samples_per_bit : (k + 1) * samples_per_bit]

    # Génération de la porteuse de référence (sans déphasage)
    ref_porteuse = np.sin(2 * np.pi * freq_port * t_segment)

    # Produit + moyenne pour détecter le bit
    produit = segment * ref_porteuse
    moyenne = np.mean(produit)

    if moyenne > 0:
        bits_demodules.append(1)
    else:
        bits_demodules.append(0)

# print(bits_démodules) : On a le signal numérique de départ

# ------------------------------------------ CNA ----------------------------------- 
# -------------------------------- Regroupement en octets ------------------------

valeurs_decodees = []
for i in range(0, len(bits_demodules), 8):
    groupe_de_bits = bits_demodules[i:i+8]
    # Conversion binaire -> décimal
    if len(groupe_de_bits) == 8: 
        bits_chaine = [str(b) for b in groupe_de_bits]
        chaine_binaire = ''.join(bits_chaine) #Permet de rejoindre les bits en une chaîne du type 01000101
        valeur_decimal = int(chaine_binaire, 2)
        valeurs_decodees.append(valeur_decimal)
        print(f"Bits : {groupe_de_bits} → Binaire : {chaine_binaire} → Décimal : {valeur_decimal}")
        
# -------------------------------------- Signal palier (CNA) ---------------------------------------

signal_palier = []
for val in valeurs_decodees:
    # Chaque valeur dure samples_per_bit * 8 car 8 bits par octet
    signal_palier.extend([val] * (samples_per_bit * 8))

signal_palier = np.array(signal_palier) / 255  # Normalisation pour revenir dans [0,1]

# Axe temporel du signal palier (même longueur que le signal)
t_paliers = np.linspace(0, duree, len(signal_palier))

plt.figure(figsize=(15, 4))
plt.plot(t_paliers[:1000 * samples_per_bit], signal_palier[:1000 * samples_per_bit], label="Signal palier")
plt.title("Signal palier issu des bits démodulés (zoom)")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.legend()
plt.show()

#Comparaison bits entrée et bits sortie
plt.figure(figsize=(15, 3))
plt.stem(bits[:100], linefmt='C0-', markerfmt='C0o', basefmt=" ", label="Bits originaux")
plt.stem(bits_demodules[:100], linefmt='C1--', markerfmt='C1x', basefmt=" ", label="Bits démodulés")
plt.legend()
plt.title("Comparaison entre les bits d'origine et les bits démodulés")
#plt.xlabel("Index")
plt.ylabel("Bit")
plt.grid(True)
plt.show()

"""
# Comparaison BPSK et signal démodulé
signal_bits = np.zeros_like(bpsk_signal)
for i, bit in enumerate(bits_demodules):
    signal_bits[i * samples_per_bit : (i + 1) * samples_per_bit] = bit

plt.figure(figsize=(15, 4))
plt.plot(t[:1000], bpsk_signal[:1000], label="Signal BPSK")
plt.plot(t[:1000], signal_bits[:1000], color='orange', linewidth=2, label="Bits démodulés", alpha=0.7)
plt.title("Comparaison entre le signal BPSK et les bits démodulés")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.legend()
plt.show()
"""


# ------------------------------- Reconstruction du signal ------------------------

# Interpolation sinus cardinal

valeurs_decodees = np.array(valeurs_decodees)
signal_rec_norm = valeurs_decodees / 255
signal_rec = signal_rec_norm * (signal_max - signal_min) + signal_min # Dénormalisation


t_rec = np.linspace(0,t_ech[-1],10000)
signal_int = np.zeros_like(t_rec)
for k in range(len(signal_rec)):
    signal_int += signal_rec[k]*np.sinc((t_rec-t_ech[k])*f_ech)

# Affichage
plt.figure(figsize=(12, 5))
plt.plot(temps,signal,'r', label='Signal de départ')
plt.plot(t_rec, signal_int, 'green', label="Signal reconstruit")
plt.title("Reconstruction du signal par interpolation sinc")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.legend()
plt.grid(True)
plt.show()

# Zoom
plt.figure(figsize=(12, 5))
plt.plot(temps[:5000],signal[:5000],'r', label='Signal de départ')
plt.plot(t_rec[:500], signal_int[:500], 'green', label="Signal reconstruit")
#plt.plot(t_ech[:7], signal_ech[:7], 'b+')
plt.scatter(t_ech[:35],signal_ech[:35], s=20, c='black',edgecolors='black', linewidths=1, marker='o', 
    label='Échantillons', zorder=2)
plt.title("Reconstruction du signal par interpolation sinc")
plt.xlabel("Temps (s)")
plt.ylabel("Amplitude")
plt.legend()
plt.grid(True)
plt.show()

# ---------------------------------- Vérification --------------------------------

# On vérifie la fiabilité de la démodulation BPSK

# Vérification de la transmission
erreurs = 0
for i in range (len(bits_demodules)) :
    if bits[i] != bits_demodules[i] :
        erreurs += 1 
BER = erreurs / ( len(bits_demodules) * 100)

print(f"Bits transmis: {len(bits)}")
print(f"Bits reçus: {len(bits_demodules)}")
print(f"BER = {BER} %")
