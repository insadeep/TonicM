"""
Created on Tue Dec 14 15:18:40 2021

@author: vamontoyaco
"""
from tonicm import toolbox
import math 

def overflow (threshold_law, dowstream_pipe_flow, dt , dowstream_pipe_time ,geometry_section, Q_lim, pipe_slope , strickler_coefficient ,
              inner_diameter, pipe_length, threshold_height, threshold_law_equation ):
    #Here we are looking at the dicharge in the network and we want to know the water level in the network over time at the storm overflow to see if it discharges.
    #First we need to know the type of pipe the network is made with. For the moment we make the assumption that we can assimilate the complex network into a single pipe.
    #This equivalent pipe need to have the average caracteristics to best represent the network. 
    #Now that we know the water level in the pipe at each time step, we can compare it to the weir level and calculate the flow that is spilled
    #We start by creating a list filled with 0 to store the date associated to spills // On cree un tableau avec des 0 pour le flow dischargeersé
    downstream_weir_dates = dowstream_pipe_time[:]
    
    #If there is a threshold law, then we apply it // Si la lois de seuil est 'oui' alors on applique la lois de dischargeersement
    #If there is not, then we calculate the spilled flow in a simple way // Si il y a pas de lois de dischargeersement alors on calcul le flow dischargeersé
    downstream_weir_discharges = [0 for i in range(len(dowstream_pipe_flow))]
    
    if threshold_law == 'yes':
        for i in range(len(dowstream_pipe_flow)):
            Q_upstream = dowstream_pipe_flow[i]
            if Q_upstream >= Q_lim:
                downstream_weir_discharges[i] = eval(threshold_law_equation)  # prend Q_amont
    
    if threshold_law == 'no':
        I = pipe_slope  
        K = strickler_coefficient
        D = inner_diameter
        b = pipe_length
        h = threshold_height
        Teta= 2* math.acos((D/2 -h)/(D/2))
    
        #We calculate the water level at each time step in the network // On cherche la hauteur de l'eau au point x à chaque pas de temps
        #water_level_in_the_network = [0 for i in range(len(final_outlet_flow))] #Creation of a list of the same length as the list "final_outlet_flow", but filled with only 0. // Je cree une liste avec des 0
        
        if geometry_section == 'Rectangular':
            Max_flow = K * I**0.5 * ((b * h)**(5/3)/(b + 2*h)**(2/3))  
            #The following slover function will calculate the water level h knowing the discharge in the network Q //  Ma fonction solveur va trouver h pour un certain Q
            for i in range(len(dowstream_pipe_flow )):
                if dowstream_pipe_flow[i] - Max_flow > 0 : 
                #For each flow in the entering the network // Pour chaque argument de ma liste
                    downstream_weir_discharges [i] = dowstream_pipe_flow [i] - Max_flow
                else: 
                    downstream_weir_discharges [i] = 0
        
        # if geometry_section == 'Circular' #The water level calculation has not been implemented yet for the circular pipe, it shall be done in the near futur
        if geometry_section == 'Circular':
            Max_flow = K*I**0.5*(1/8 *(Teta- math.sin(Teta)) * D**2)**(5/3)/((0.5*Teta*D)**(2/3)) 
            #The following slover function will calculate the water level h knowing the discharge in the network Q //  Ma fonction solveur va trouver h pour un certain Q
            for i in range(len(dowstream_pipe_flow )):
                if dowstream_pipe_flow[i] - Max_flow > 0 : 
                #For each flow in the entering the network // Pour chaque argument de ma liste
                    downstream_weir_discharges [i] = dowstream_pipe_flow [i] - Max_flow
                else: 
                    downstream_weir_discharges [i] = 0
                    
                    
        # if geometry_section == 'Ovoidal' #The water level calculation has not been implemented yet for the ovoidal pipe, it shall be done in the near futur
    
    #downstream_weir_discharges  and downstream_weir_dates are the variables important     
    CSO_days_spill = toolbox.Days_of_spill (downstream_weir_dates,downstream_weir_discharges)
    CSO_Num= len(CSO_days_spill)
    CSO_VOL_deversé = sum (downstream_weir_discharges) * dt * 60
    CSO_VOL_amont_deversoir= sum(dowstream_pipe_flow)*dt*60

    return CSO_VOL_deversé , CSO_Num , CSO_days_spill , CSO_VOL_amont_deversoir , dowstream_pipe_flow , downstream_weir_discharges
