"""
Created on Wed Apr 27 15:09:10 2022

@author: vamontoyaco
"""
import math 
from tonicm import toolbox
import xlrd
import datetime
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

def ECP(Q_base, full_study_period, time_step,
        rain_time,rain_intensity,
        
        starting_date, ending_date,
        catchment_surface, pourcenage_permeable_surface, pourcentage_desimp_surface,
        Infiltration_coefficient,
        Initial_losses ):

    #starting_date = datetime.datetime.strptime(starting_date, '%Y-%m-%d %H:%M:%S')
    #ending_date = datetime.datetime.strptime(ending_date, '%Y-%m-%d %H:%M:%S')
    
    starting_date = datetime.strptime(starting_date, '%Y-%m-%d %H:%M:%S')
    ending_date = datetime.strptime(ending_date, '%Y-%m-%d %H:%M:%S')
    
    Infiltration_coefficient= Infiltration_coefficient/ (pourcenage_permeable_surface)
    
    #ECP permanente 
    #ECP_flow_base = [Q_base*0.001 for i in range(len(full_study_period))]

    #Read rainfile========================================================
    "#1 File reading and data convertion" 

    rain_date=rain_time
    rain_intensity=rain_intensity
    
    
    "#2 Selection of the desired rain period // Je selectione la pluie que je veux a la date de debut """
    """NB: Rain is in millimeters // NB: La pluie est en mm"""
    #We convert the starting_date and ending_date parameters in datetime.datetime format // je tranforme mes dates de debut en datatime, bien verifier qu'il n'y a pas d'espace dans le string d'entrée
 
    # We select the desired period of time and the intensity associated // Je crée un nouveau tableau que avec les dates et les intenstés souhaitées
    date_period = [] #Initialization of a list designed to store the studied period of time
    intensity_period = []  #Initialization of a list designed to store the rain intensity associated to each time step in the studied period of time
    number_rains= 0 #to count how many rains
    
    for i in range(len(rain_date)):
        if starting_date <= rain_date[i] and ending_date >= rain_date[i]:
            intensity_period.append(rain_intensity[i])
            date_period.append(rain_date[i])
    
    """#3 Transformation of the gross rain into effective rain by substracting the initial losses, then transformation of the effective rain into discharge at the outlet (production and transfert function)
     // J'enleve les pertes initiales a la pluie brute puis je transforme la pluie nette obtenue en débit à l'exutoire (fonction de production et de transfert)"""
    temporary_intensity_list = [] #Initialization of a temporary list of intensity that will be used then erased // a eliminer apres
    temporary_discharge_list=[] #Initialization of a temporary list of discharges that will be used then erased
    temporary_date_list = [] #Initialization of a temporary list of date that will be used then erased // a eliminer apres
    outlet_flow = [] #Initialization of a list of discharge values at the outlet on each time step // ce que je veux obtenir :)
    
    
    for i in range(len(date_period)-1):
        temporary_intensity_list.append(intensity_period[i])
        temporary_date_list.append(date_period[i])
        
        if date_period[i+1] - date_period[i] > timedelta(seconds=120959):#This line of code is used to check that the data for the selected period correspond to a single rainfall or to several (The criteria used here is the interval of time between to rain measurements. In Lyon, we know that if we record a rain measure at the time t and another 4 hours later, then we have two different rain event (4 hours = 14400 seconds))// On vérifie qu'on esr dans la meme pluie, sinon...
        #Depending on the nature of the rain (if the rain is "small", "medium" or "big" - the 3 groups of rain which have been identified on Lyon city - the transformation function will not give the same results because Initial losses and Run-off Coefficient are differents. To check in which category the rain of the studied period is, we sum the intensity over duration to obtain the cumulative rainfall // on fait la somme, est ce que c'est une petite pluie ou grande pluie ?
            number_rains= number_rains + 1#to count how many rains
            
        #We use the "FCT_REMOVE_INITIAL_LOSSES" function from the "TONIC_ENG_Toolbox" program to remove the initial losses from the rain // Utilisation de la fonction "FCT_Remove_Initial_Losses" dans le programme "TONIC_ENG_Toolbox" pour enlever les pertes initiales de la pluie
            temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, Initial_losses) #We remove the initial losses
        #We tranform net rainfall into flow 
            temporary_discharge_list = [j*(10/(time_step*60))*catchment_surface* pourcenage_permeable_surface*Infiltration_coefficient for j in temporary_intensity_list] #We transform the effective rain into discharge at the outlet through ???????????MODEL???????
   
            for j in range(len(temporary_intensity_list)):
            #We store the flows calculated on each time step into the "outlet_flow" list 
                outlet_flow.append(temporary_discharge_list[j])
    
            temporary_intensity_list = [] #We clear the list
            temporary_date_list = []
            temporary_discharge_list = []
    
    # We do exactly the same calculation with the last rain of the given period // Pour la derniere liste/pluie de l'intervale qui reste on fait la meme chose
        if i+1 == (len(date_period)-1):  # For the last rain of the given period // Pour la derniere pluie de l'intervale
        
            #We keep the last element // On sauvergarde le dernier element 
            temporary_intensity_list.append(intensity_period[i+1])  
            temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, Initial_losses)
            temporary_discharge_list= [j*(10/(time_step*60))*catchment_surface*pourcenage_permeable_surface*Infiltration_coefficient for j in temporary_intensity_list]
    
         #We store the flows calculated into the "outlet_flow" list 
            for j in range(len(temporary_intensity_list)):
                outlet_flow.append(temporary_discharge_list[j])


#On regenere la periode complete 
###############################################################################

    regenerated_rain_date=[] #Initialization of a list that will store all the dates in the given period
    infiltrated_regenerated_flow=[] #Initialization of a list that will store the flow on each time step for the given period on the permeable part of the catchment
    time_step_string = str(time_step) + 'min'
    #We regenerate all the dates between "starting_date" and "ending_date" with the time_step frequency. // Je regenere toutes les dates par un intervalle de temps de 'T' qui est de 1 minute
    regenerated_rain_date = pd.date_range(start= starting_date, end= ending_date, freq= time_step_string) 
    #Then we fill the permeable_regenerated_flow and the infiltrated_regenerated_flow list with 0 values.
    
    #J'ajoute le debit null partout ou il a pas plu
    for i in range(len(regenerated_rain_date)):
        infiltrated_regenerated_flow.append(0)
    
    #We go through each date of the "regenerated_rain_date" list and we look in the "rain_date" list if flows has 
    #been measured on this date. If it does, we replace the 0 in the "regenerated_rain_date" list by the 
    #value of the flow stored in the "permeable_outlet_flow" and "infiltrated_outlet_flow" lists.
    j=0 
    taille= len(date_period)-1
    for i in range(len(regenerated_rain_date)):
        if j == taille and date_period[j] == regenerated_rain_date[i]: 
            infiltrated_regenerated_flow[i]= outlet_flow[j]
            
        if j != taille and date_period[j] == regenerated_rain_date[i]:  
            infiltrated_regenerated_flow[i]= outlet_flow[j]
            j += 1

   

    Q_up_RII_list= infiltrated_regenerated_flow
    Q_up_PII_list = [ Q_base*0.001 for j in range(len(full_study_period))]
    
    return Q_up_RII_list , Q_up_PII_list

