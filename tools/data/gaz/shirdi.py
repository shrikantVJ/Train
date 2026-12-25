"""Puntamba to Shirdi, and lines of their own for the two Vande Bharats of 10 February 2023."""
from gaz.rivers import R
from gaz.places import P, H, M, J, X, GEN
from gaz.stations import q
W = 'https://en.wikipedia.org/wiki/'; s = lambda n: n + '_railway_station'; VS = {'only': ('22223',)}; VR = {'only': ('22226',)}
ST = {'SNSI': q(4, 504, s('Sainagar_Shirdi'), tier=1, note='Opened in 2009.')}
PLACES = [M('Sai Baba temple, Shirdi', (19.7664, 74.4770), 'temple_mh', 80, W + 'Shirdi', max=6000), M('Sugar cane and guava gardens', ('PB', 'SNSI', .5, 'N', 300), None, 5000), J('Puntamba junction', 'PB', 'Daund, Shirdi'), X('Puntamba', 'PB', 'SNSI', .3), X('Shirdi', 'PB', 'SNSI', .7)]
TOWNS = [('SNSI', 'Shirdi', 36004)]
CHECKED = {'Shirdi': W + 'Shirdi'}
FACTS = [
 (('BY', 'DR', .5), 'Twins', 'This Vande Bharat and the one to Solapur both began on 10 February 2023.', W + 'Mumbai_CSMT%E2%80%93Sainagar_Shirdi_Vande_Bharat_Express ; ' + W + 'Mumbai_CSMT%E2%80%93Solapur_Vande_Bharat_Express', VS),
 (('SNSI',), 'Shirdi', 'Sai Baba came here in the mid 1850s and stayed. The station opened only in 2009.', W + 'Shirdi ; ' + W + s('Sainagar_Shirdi')),
 (('KWV', 'KEM', .5), 'Longer than before', 'This Vande Bharat began on 10 February 2023. In August 2025 it grew to 20 coaches.', W + 'Mumbai_CSMT%E2%80%93Solapur_Vande_Bharat_Express', VR)]
