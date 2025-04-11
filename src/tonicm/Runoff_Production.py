"""
Created on Fri Mar 19 13:04:58 2021

@author: vamontoyaco
"""
#We import all the needed libraries for the model to run. The three first "libraries" are functions created and stored in other python files which we call tohelp us calculate specific part of the model.
from tonicm import toolbox
from tonicm import Production_Transfer as TPT
from tonicm import Wastewater_Production as TDWWWP

from scipy import optimize
import xlrd
import datetime
import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.dates as mdates
import time
import math
from sympy.solvers import solve
from sympy import Symbol

def Bassin_versant (catchment_surface, pourcentage_impermeable_surface,
                    pourcentage_desimp_impermeable_surface, small_rain_limitation,
                    big_rain_limitation,population , daily_WW_production_per_inhab,
                    starting_date, ending_date , 
                    small_RC, medium_RC, big_RC, FRII_RC,                                                        
                    small_imp_IL,medium_imp_IL ,big_imp_IL, 
                    small_perm_IL, medium_perm_IL , big_perm_IL,
                    rain_time,rain_intensity,time_step,
                    PII , WW_production_pattern_file, 
                    WW_pattern_time_step, WW_pattern_date_column, WW_pattern_discharge_column, WW_pattern_first_row_number):
             
    impermeable_surface_avant = pourcentage_impermeable_surface *  catchment_surface #en Ha
    permeable_surface = catchment_surface - impermeable_surface_avant  #Surface of the permeable part of the catchment
 
    #Je modifie ma surface impermeable que si necesaire 
    impermeable_desimp_surface = pourcentage_desimp_impermeable_surface *  catchment_surface
    
    if impermeable_desimp_surface > impermeable_surface_avant : 
        impermeable_surface = 0 
    else: 
        impermeable_surface = impermeable_surface_avant - impermeable_desimp_surface

    WW_production_pattern_file = xlrd.open_workbook(WW_production_pattern_file) #Please replace the string by the path of your daily wastewater production pattern file
    WW_pattern_sheet = WW_production_pattern_file.sheet_by_name('Feuille UTILISATEUR') #Please replace the string by the name of the excel file on which your daily wastewater pattern is stored 
    
    #I calcule the run off coefficient for every especific surface throught the global run off coefficient  [RATIO]
    pourcentage_permeable_surface = 1- pourcentage_impermeable_surface 
    
    small_imp_RC=   small_RC  / (pourcentage_impermeable_surface)  #[RATIO]
    small_perm_RC=  0  #[RATIO]

    medium_imp_RC=  medium_RC / (pourcentage_impermeable_surface)  #[RATIO]
    medium_perm_RC= 0  #[RATIO]

    big_imp_RC=    small_RC / (pourcentage_impermeable_surface)  #[RATIO]
    big_perm_RC =  (big_RC - small_RC - FRII_RC) / (pourcentage_permeable_surface)  #[RATIO]   


    """======== Discharge at the outlet of the impermeable catchment // flow a l'exutoire partie Impermeable ==================================================="""
    #We obtain two varaibles: // Je recupere ici deux variables :
    #1- "impermeable_outlet_discharge": the list of the discharges calculated on each time step for the impermeable catchment //1- "impermeable_outlet_discharge": le flow sur chaque pas de temps de la pluie
    #2- "impermeable_outlet_date": the list of dates associated to the discharges //2- "impermeable_outlet_date": Les dates correspondante au fichier pluie
    
    impermeable_outlet_discharge = []
    impermeable_outlet_date = []
    

    impermeable_outlet_discharge, impermeable_outlet_date = TPT.FCT_PRODUCTION_TRANSFER(rain_time,rain_intensity,time_step,
    starting_date, ending_date,
    impermeable_surface, small_rain_limitation, big_rain_limitation, small_imp_RC,
    medium_imp_RC, big_imp_RC, small_imp_IL, medium_imp_IL, big_imp_IL)
    
    """====== Discharge at the outlet of the permeable catchment // flow a l'exutoire partie Permeble =========================================================="""
    #We obtain two varaibles: // Je recupere ici deux variables :
    #1- "permeable_outlet_discharge": the list of the discharges calculated on each time step for the permeable catchment // 1- "permeable_outlet_discharge": le flow sur chaque pas de temps de la pluie
    #2- "permeable_outlet_date": the list of dates associated to the discharges //2- "permeable_outlet_date": Les dates correspondante au fichier pluie
    
    permeable_outlet_discharge = []
    permeable_outlet_date = []

    permeable_outlet_discharge, permeable_outlet_date = TPT.FCT_PRODUCTION_TRANSFER(rain_time,rain_intensity,time_step,
    starting_date, ending_date,
    permeable_surface, small_rain_limitation, big_rain_limitation, small_perm_RC,
    medium_perm_RC, big_perm_RC, small_perm_IL, medium_perm_IL, big_perm_IL)
    
    """===== Regenerating run-off flow chronicle on the permeable and impermeable catchments // Regenere la chronique de flow EP du BV impermeable et permeable ====="""
    #To regenerate the run-off flow, we use the same variables as in before and we regenrate all the date between "starting-date" and "ending_date". Each date on which there was no rain is given a 0.
    #// Si on veut regenerer la pluie on prend les memes variables que dans les lignes precedantes et on regenere toutes Les dates de la date de debut à la date de fin et on mets un flow = 0 par defaut
    
    impermeable_outlet_date, impermeable_outlet_discharge, permeable_outlet_discharge = toolbox.FCT_RAIN_REGENERATION(impermeable_outlet_date,
    impermeable_outlet_discharge, permeable_outlet_discharge, starting_date, ending_date, WW_pattern_time_step)

    """======= Wastewater flow production // Production de mon flow eau ussée ========================================================"""
    #To have the wastewater production during the studied period // Si je veux le flow eau usée en temps de pluie et en temps sec
    #We obtain two variables: // Je recupere deux variables:
    #1- "WW_discharge": list of the wastewater flow (m3/s) at each time step of the studied period // #1- "WW_discharge": contenant tout les flow par intervale de temps en m3/s
    #2- "dry_and_wet_weather_date": list of all dates of the studied period, separated by the time interval"WW_pattern_time_step" // 2- "dry_and_wet_weather_date": contient les dates d'un intervale de D_EU depuis la date de debut jusqu'a la date de fin
    
    WW_discharge = []
    dry_and_wet_weather_date = []
    
    WW_discharge, dry_and_wet_weather_date = TDWWWP.FCT_DRY_WET_WEATHER_WW_PRODUCTION(WW_pattern_sheet,
    WW_pattern_date_column, WW_pattern_first_row_number, WW_pattern_discharge_column, impermeable_outlet_date,
    population, daily_WW_production_per_inhab, starting_date, ending_date, WW_pattern_time_step, PII)

    #--------------------------------The list of flow i want to get out of the function -----------------------------------------------------
    
    Q_up_imp_before_list= impermeable_outlet_discharge
    Q_up_per_list=  permeable_outlet_discharge
    Q_up_WW_list=  WW_discharge
    
    return Q_up_imp_before_list, Q_up_per_list,Q_up_WW_list 