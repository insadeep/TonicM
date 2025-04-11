"""
Created on Mon Mar 15 14:58:31 2021
@author: vamontoyaco

In this code, we are going to retrieve rainfall data from an excel file and transform it into a flow hydrograph at the outlet. // Dans ce code je cherche à lire mes données de pluies et les tranformer en hydrographe de debit a l'exutoire.
We read the rain excel data which have an aquisition time of 1 minute // Je lis des pluies qui ont un pas de temps de 1 min (donc des mm en entrée)???????????????????????????????????????
"""
import datetime #Library needed to deal with Excel time data // librairie nécessaire pour manipuler des fichiers excel sous Python
from tonicm import toolbox #Code created to stock small usefull functions in one file // Les fonctions que j'ai crée
import xlrd
import math
import pandas as pd
from datetime import datetime, timedelta


def FCT_PRODUCTION_TRANSFER(rain_time,rain_intensity,time_step,
                            starting_date, ending_date, catchment_surface, 
                            small_rain, big_rain, small_RC, medium_RC, big_RC,
                            small_IL, medium_IL, big_IL):
#-----------------------------------------------------------------------------------------------#    
    #WARNING: input parameters must be of the following form:
        #file: the path to the excel file on which your rain data are stored
        #sheet: the numero of the sheet in which the studied data are recorded
        #date_column_num: the numero of the column in which date are stored (BEWARE, in python, numerotation start by zero. For instance, the first element of a list L is the zero one L[0])
        #intensity_column_num: the numero of the colomn in which intensity are stored
        #num_row: the numero of the row from which the data are stored (if your columns have names, please do not select the row with the names but the following one instead)
        #starting_date: date and time of the begining of the studied period (format: '2007-01-01 01:20:17' for the 1st of January 2007 at 01 hours, 20 minutes and 17 seconds )
        #ending_date: date and time of the end of the studied period
        #catchment_surface: the surface of the studied water shed (in hectares)
        #small_rain: cumulative rainfall limit for small rains (millimeters)
        #big_rain: cumulative rainfall limit for big rains(millimeters)
        #small_RC: Run-off coefficient for small rains (float)
        #medium_RC:R un-off coefficient for medium rains (float)
        #big_RC: Run-off coefficient for big rains (float)
        #small_IL: Initial losses for small rains (float)
        #medium_IL:Initial losses for medium rains (float)
        #big_IL:Initial losses for big rains (float)
        #time_step: acquisition time of the rain gauge (minutes)

    #This function returns:
        #outlet_flow: the list of discharge at the outlet (m3/s)
        #date_period: the list of date associated to the flow
#------------------------------------------------------------------------------------------------#
    rain_date =rain_time
    rain_intensity=rain_intensity
    
    
    
    #We convert each excel date stored in the "rain_date" list (format: float) into string then into datetime.datetime // Je tranforme en string chaque ligne de la liste
    #for i in range(len(rain_date)):
    #    rain_date[i] = xlrd.xldate.xldate_as_datetime(rain_date[i],0) #Conversion to datetime.datetime
    
    "#2 Selection of the desired rain period // Je selectione la pluie que je veux a la date de debut """
    """NB: Rain is in millimeters // NB: La pluie est en mm"""
    #We convert the starting_date and ending_date parameters in datetime.datetime format // je tranforme mes dates de debut en datatime, bien verifier qu'il n'y a pas d'espace dans le string d'entrée
    #starting_date = datetime.datetime.strptime(starting_date, '%Y-%m-%d %H:%M:%S')
    #ending_date = datetime.datetime.strptime(ending_date, '%Y-%m-%d %H:%M:%S')
    
    starting_date = datetime.strptime(starting_date, '%Y-%m-%d %H:%M:%S')
    ending_date = datetime.strptime(ending_date, '%Y-%m-%d %H:%M:%S')
    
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
    coefficient= 0.16667 #Coefficient used to convert intensity*catchment_surface*run-off coefficent into flows in m3/s
    
    
    for i in range(len(date_period)-1):
        temporary_intensity_list.append(intensity_period[i])
        temporary_date_list.append(date_period[i])
        
        if date_period[i+1] - date_period[i] > timedelta(seconds=1440):#This line of code is used to check that the data for the selected period correspond to a single rainfall or to several (The criteria used here is the interval of time between to rain measurements. In Lyon, we know that if we record a rain measure at the time t and another 4 hours later, then we have two different rain event (4 hours = 14400 seconds))// On vérifie qu'on esr dans la meme pluie, sinon...
        #if date_period[i+1] - date_period[i] > datetime.timedelta(seconds=1440):
        #Depending on the nature of the rain (if the rain is "small", "medium" or "big" - the 3 groups of rain which have been identified on Lyon city - the transformation function will not give the same results because Initial losses and Run-off Coefficient are differents. To check in which category the rain of the studied period is, we sum the intensity over duration to obtain the cumulative rainfall // on fait la somme, est ce que c'est une petite pluie ou grande pluie ?
            number_rains= number_rains + 1#to count how many rains
            cumulative_rainfall=sum(temporary_intensity_list)
            
            #We use the "FCT_REMOVE_INITIAL_LOSSES" function from the "TONIC_ENG_Toolbox" program to remove the initial losses from the rain // Utilisation de la fonction "FCT_Remove_Initial_Losses" dans le programme "TONIC_ENG_Toolbox" pour enlever les pertes initiales de la pluie
            if cumulative_rainfall <= small_rain: #The studied rain is considered to be small. Consequently we use the initial losses that fit the small rain group
                temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, small_IL) #We remove the initial losses
                temporary_discharge_list = [j*(10/(time_step*60))*catchment_surface*small_RC for j in temporary_intensity_list] #We transform the effective rain into discharge at the outlet through ???????????MODEL???????
                
            elif cumulative_rainfall > small_rain and cumulative_rainfall < big_rain: #The studied rain is considered to be medium, so we use medium initial losses to perform the Remove intitial losses function
                temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, medium_IL)
                temporary_discharge_list = [j*(10/(time_step*60))*catchment_surface*medium_RC for j in temporary_intensity_list] 
                
            else: #Cumulative_rainfall >= big_rain:
                temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, big_IL)
                temporary_discharge_list = [j*(10/(time_step*60))*catchment_surface*big_RC for j in temporary_intensity_list]
                
            for j in range(len(temporary_intensity_list)):
                #We store the flows calculated on each time step into the "outlet_flow" list // Je sauvegarde mes debits
                outlet_flow.append(temporary_discharge_list[j])
    
            temporary_intensity_list = [] #We clear the list
            temporary_date_list = []
            temporary_discharge_list = []
    
    # We do exactly the same calculation with the last rain of the given period // Pour la derniere liste/pluie de l'intervale qui reste on fait la meme chose
        if i+1 == (len(date_period)-1):  # For the last rain of the given period // Pour la derniere pluie de l'intervale
        
            #We keep the last element // On sauvergarde le dernier element 
            temporary_intensity_list.append(intensity_period[i+1])
    
            if sum(temporary_intensity_list) <= small_rain:
                #If the condition is true, the rain is small and we use small_IL to remove initial losses 
                temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, small_IL)
                temporary_discharge_list= [j*(10/(time_step*60))*catchment_surface*small_RC for j in temporary_intensity_list]
               
            elif sum(temporary_intensity_list) > small_rain and sum(temporary_intensity_list) < big_rain:
                #Medium rain
                temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, medium_IL)
                temporary_discharge_list= [j*(10/(time_step*60))*catchment_surface*medium_RC for j in temporary_intensity_list]
                
            else: #if sum(temporary_intensity_list) >= big_rain:
                #Big rain
                temporary_intensity_list = toolbox.FCT_REMOVE_INITIAL_LOSSES(temporary_intensity_list, temporary_date_list, big_IL)
                temporary_discharge_list = [j*(10/(time_step*60))*catchment_surface*big_RC for j in temporary_intensity_list]
                  
           #We store the flows calculated into the "outlet_flow" list // On sauvergarde la liste dans notre variable de sortie
            for j in range(len(temporary_intensity_list)):
                outlet_flow.append(temporary_discharge_list[j])

             
    return(outlet_flow, date_period)
   
    
