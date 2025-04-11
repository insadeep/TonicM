"""
Miscellaneous toolbox functions.

Created on Fri Mar 19 13:04:58 2021

@author: vamontoyaco
"""
import math
import datetime as dt
import pandas as pd
import copy
import statistics
from datetime import datetime

def xldate_to_datetime(xldatetime):
    """
    Convert a datetime as stored in Excel (a float) to a python datetime object.

    Parameters
    ----------
    xldatetime : float
        The Excel datetime representation to convert.

    Returns
    -------
    datetime
        The corresponding python datetime object.

    Notes
    -----
    Excel stores datetime as a float, where the whole number part is the number of
    days since December 30, 1899 and the fractional part is the number of seconds
    since midnight divided by 24*60*60.
    """
    tempDate = datetime.datetime(1899, 12, 30)
    (days, portion) = math.modf(xldatetime)

    deltaDays = datetime.timedelta(days=days)
    #changing the variable name in the edit
    secs = int(24 * 60 * 60 * portion)
    detlaSeconds = datetime.timedelta(seconds=secs)
    TheTime = (tempDate + deltaDays + detlaSeconds )
    return (TheTime.strftime("%Y-%m-%d %H:%M:%S"))

def FCT_REMOVE_INITIAL_LOSSES(intensity_period, date_period, initial_losses): 
    """
    Adjusts the intensity period to account for initial losses.

    This function computes the effective intensity by removing initial losses
    from the given intensity period. If the accumulated intensity does not 
    exceed the initial losses, it contributes to the initial losses without 
    affecting the effective intensity. Once the initial losses are covered, 
    the remaining intensity is added to the effective intensity.

    Parameters
    ----------
    intensity_period : list of float
        A list representing the intensity values over time.
    date_period : list
        A list representing the corresponding dates or periods. (Currently unused)
    initial_losses : float
        The initial losses that need to be subtracted from the intensity period.

    Returns
    -------
    list of float
        The effective intensity after accounting for initial losses.

    Notes
    -----
    Input parameters must be in the following format:
    - initial_losses: a positive float (millimeters)
    - intensity_period: intensity on each time step (millimeters per minutes)

    """

    effective_intensity = []
    IL = 0
    for i in range(len(intensity_period)):
        if initial_losses == IL:
            effective_intensity.append(intensity_period[i])
        if IL < initial_losses : #why not a while loop : while IL < initial losses????
            if (IL + intensity_period[i])<= initial_losses:
                IL += intensity_period[i]
                effective_intensity.append(0)
            else:
                effective_intensity.append(intensity_period[i]-(initial_losses - IL))
                IL = initial_losses          
    return(effective_intensity)

def FCT_RAIN_REGENERATION(rain_date, impermeable_outlet_flow, 
                    permeable_outlet_flow, starting_date, ending_date, time_step):
    """
    Regenerates the rain data with the given time step. For each date in the given period, 
    the function looks if a flow has been measured on this date. If it does, the flow is 
    added in the "permeable_regenerated_flow" and "impermeable_regenerated_flow" lists 
    at the corresponding index. If not, the value of the flow is 0.

    Parameters
    ----------
    rain_date : list of datetime
        A list representing the dates of the rain data.
    impermeable_outlet_flow : list of float
        A list representing the flow on each time step for the impermeable part of the catchment.
    permeable_outlet_flow : list of float
        A list representing the flow on each time step for the permeable part of the catchment.
    starting_date : datetime
        The starting date of the period.
    ending_date : datetime
        The ending date of the period.
    time_step : str
        The time step frequency.

    Returns
    -------
    list of datetime, list of float, list of float
        The list of dates, regenerated with the step time on the studied period, 
        the list of flow on each time step for the impermeable part of the catchment (=0 m3/s if no discharge was measured on a time),
        the list of flow on each time step for the permeable part of the catchment (=0 m3/s if no discharge was measured on a time).
    
    Notes
    -----
    Input parameters must be in the following format:
    - rain_date: list of dates (string datetime.datetime)
    - impermeable_outlet_flow: list of flows on the impermeable part of the cathment (m3/s)
    - permeable_outlet_flow: list of flows on the permeable part of the catchment (m3/s)
    - starting_date: first date of the studied period (string datetime.datetime ('%Y-%m-%d %H:%M:%S'))
    - ending_date: last date of the studied period (string datetime.datetime ('%Y-%m-%d %H:%M:%S'))
    - time_step: (string)

    """
    regenerated_rain_date=[] #Initialization of a list that will store all the dates in the given period
    permeable_regenerated_flow=[] #Initialization of a list that will store the flow on each time step for the given period on the permeable part of the catchment
    impermeable_regenerated_flow=[] #Initialization of a list that will store the flow on each time step for the given period on the permeable part of the catchment

    #We regenerate all the dates between "starting_date" and "ending_date" with the time_step frequency. // Je regenere toutes les dates par un intervalle de temps de 'T' qui est de 1 minute
    regenerated_rain_date = pd.date_range(start= starting_date, end= ending_date, freq= time_step) 
    #Then we fill the permeable_regenerated_flow and the impermeable_regenerated_flow list with 0 values.
    for i in range(len(regenerated_rain_date)):
        permeable_regenerated_flow.append(0)
        impermeable_regenerated_flow.append(0)
    
    #We go through each date of the "regenerated_rain_date" list and we look in the "rain_date" list if flows has 
    #been measured on this date. If it does, we replace the 0 in the "regenerated_rain_date" list by the 
    #value of the flow stored in the "permeable_outlet_flow" and "impermeable_outlet_flow" lists.
    j=0 
    taille= len(rain_date)-1
    for i in range(len(regenerated_rain_date)):
        if j == taille and rain_date[j] == regenerated_rain_date[i]: 
            permeable_regenerated_flow[i]= permeable_outlet_flow[j]
            impermeable_regenerated_flow[i]= impermeable_outlet_flow[j]
            
        if j != taille and rain_date[j] == regenerated_rain_date[i]:  
            permeable_regenerated_flow[i]= permeable_outlet_flow[j]
            impermeable_regenerated_flow[i]= impermeable_outlet_flow[j]
            j += 1
              
    return (regenerated_rain_date, impermeable_regenerated_flow, permeable_regenerated_flow)

def Days_of_spill(Dates_discharge, Discharges):
    """
    Identifies and returns the unique days on which discharges occur.

    This function iterates through the given discharges and their corresponding
    dates, identifying the dates on which a positive discharge is recorded. It 
    then filters out duplicate entries for the same day, ensuring that each 
    day appears only once in the result.

    Parameters
    ----------
    Dates_discharge : list of datetime
        A list of datetime objects representing the dates of discharge measurements.
    Discharges : list of float
        A list of float values representing the discharge measurements.

    Returns
    -------
    list of datetime
        A list of unique datetime objects representing the days on which 
        positive discharges occurred.
    """

    Table_of_days_of_spill = []
    # I will check all my discharges and see when is positives , if it is so  i keep the date correspording
    for i in range(len(Discharges)):
        if Discharges[i] > 0:
            Table_of_days_of_spill.append(Dates_discharge[i])
    # I will clean my table

    a = []
    for i in range(len(Table_of_days_of_spill)):

        if 1 <= i:
            if Table_of_days_of_spill[i].day != Table_of_days_of_spill[i-1].day:
                a.append(Table_of_days_of_spill[i])
        else:
            a.append(Table_of_days_of_spill[i])

    del Table_of_days_of_spill
    Table_of_days_of_spill = copy.copy(a)
    del a
    return (Table_of_days_of_spill)

def Biais_Nash_Spill_Days(Dates_when_spill,
                           List_period_dates_observed, List_period_flow_observed,
                           List_period_dates_simulated, List_period_flow_simulated):
    """
    Computes the bias and Nash-Sutcliffe efficiency of a hydrological model over a given period.

    Parameters
    ----------
    Dates_when_spill : list of datetime
        A list of datetime objects representing the dates of spill events.
    List_period_dates_observed : list of datetime
        A list of datetime objects representing the dates of observed discharge measurements.
    List_period_flow_observed : list of float
        A list of float values representing the observed discharge measurements.
    List_period_dates_simulated : list of datetime
        A list of datetime objects representing the dates of simulated discharge measurements.
    List_period_flow_simulated : list of float
        A list of float values representing the simulated discharge measurements.

    Returns
    -------
    tuple of float
        A tuple containing the bias and Nash-Sutcliffe efficiency of the model.
    """
    Q_dayly = []
    T_dayly = []
    Q_spilling_days_of_the_year_obs = []
    T_spilling_days_of_the_year_obs = []
    Q_max_spilling_days_of_the_year_obs = []

    Q_spilling_days_of_the_year_sim = []
    T_spilling_days_of_the_year_sim = []
    Q_max_spilling_days_of_the_year_sim = []

    # FOR OBSERVED DATA
    for i in range(len(Dates_when_spill)):  # For every day when we have a spill
        for j in range(len(List_period_dates_observed)):  # We see all list of observed

            if Dates_when_spill[i].month == List_period_dates_observed[j].month and Dates_when_spill[i].day == List_period_dates_observed[j].day:
                # We take all the Q of this spill day
                Q_dayly.append(List_period_flow_observed[j])
                T_dayly.append(List_period_dates_observed[j])
                
        for k in range(len(Q_dayly)):       #je veux une seule liste de données  
            Q_spilling_days_of_the_year_obs.append(Q_dayly[k])
            T_spilling_days_of_the_year_obs.append(T_dayly[k])
        
        Q_max_spilling_days_of_the_year_obs.append(max(Q_dayly))
        Q_dayly = []
        T_dayly = []

    # FOR SIMULATED DATA
    for i in range(len(Dates_when_spill)):  # For every day when we have a spill
        for j in range(len(List_period_dates_simulated)):  # We see all list of observed

            if Dates_when_spill[i].month == List_period_dates_simulated[j].month and Dates_when_spill[i].day == List_period_dates_simulated[j].day:
                # We take all the Q of this spill day
                Q_dayly.append(List_period_flow_simulated[j])
                T_dayly.append(List_period_dates_simulated[j])
                
        for k in range(len(Q_dayly)):       #je veux une seule liste de données
            Q_spilling_days_of_the_year_sim.append(Q_dayly[k])
            T_spilling_days_of_the_year_sim.append(T_dayly[k])
        
        Q_max_spilling_days_of_the_year_sim.append(max(Q_dayly))
        Q_dayly= []
        T_dayly= []

    Biais = []
    Nash= []
    
    # I calculate my biais OF THE MAXIMUM SPILL FLOW OF THE DAYS OF THE PERIOD
    # FOR EVERY DAY OF SPILL I TAKE THE MAXIMUM FLOW(OBSERVATION AND SIMULATION)
    # I CALCULATE THE BIAIS OF THOSE MAX 
    for i in range(len(Q_max_spilling_days_of_the_year_obs)):
        Biais.append(
            Q_max_spilling_days_of_the_year_obs[i] - Q_max_spilling_days_of_the_year_sim[i])
    
    if len(Biais)==0 : #if our simulaiton don't reproduce a spill but observation yess
        Biais= 'Simulation do not spill'
        Nash= 'Simulation do not spill'
    else:         
        Biais = sum(Biais)/len(Biais)
    
        #Je calcule mon Nash sur les debits deversées
        New_table_spill_flow= []
        New_table_spill_date= []
        
    #Je selectionne les debits qui correspondent au memes durées 
        for i in range(len(T_spilling_days_of_the_year_obs)):
            for j in range(len(T_spilling_days_of_the_year_sim)):      
            #if simulations date are equal to obs so i take the flow that i will compare with nash
                if T_spilling_days_of_the_year_obs[i]== T_spilling_days_of_the_year_sim[j]:
                    New_table_spill_flow.append(Q_spilling_days_of_the_year_sim[j])
                    New_table_spill_date.append(T_spilling_days_of_the_year_sim[j]) # just to check if date are the same 
    #NASH
        
        Numerateur=[]
        Denominateur=[]
        Moyenne=[]
        
        Moyenne= statistics.mean(Q_spilling_days_of_the_year_obs)
        #Petit for pour faire la soustraction de chaque membre
        for i in range(len(Q_spilling_days_of_the_year_obs)):
            Numerateur.append((Q_spilling_days_of_the_year_obs[i] - New_table_spill_flow[i])**2)
            Denominateur.append((Q_spilling_days_of_the_year_obs[i] - Moyenne)**2)
        
        Numerateur= sum(Numerateur)
        Denominateur=  sum(Denominateur)
        
        Nash= 1- (Numerateur/Denominateur)
        
        #Just details 
        Biais= round(Biais,2)
        Nash= round(Nash,2)

    return (Biais, Nash)

def Nash_period(List_period_dates_observed, List_period_flow_observed,List_period_dates_simulated, List_period_flow_simulated):
    """
    Compute the Nash-Sutcliffe model efficiency coefficient for a given period.

    Parameters
    ----------
    List_period_dates_observed : list of datetime
        The list of dates of the observed period.
    List_period_flow_observed : list of float
        The list of flows of the observed period.
    List_period_dates_simulated : list of datetime
        The list of dates of the simulated period.
    List_period_flow_simulated : list of float
        The list of flows of the simulated period.

    Returns
    -------
    float
        The Nash-Sutcliffe model efficiency coefficient.

    Notes
    -----
    The Nash-Sutcliffe model efficiency coefficient is a normalized statistic that
    determines the relative magnitude of the residual variance ("noise") compared
    to the measured data variance ("signal"). The values of the Nash-Sutcliffe
    model efficiency coefficient range from -1 (worst possible forecast) to 1
    (perfect forecast). A Nash-Sutcliffe model efficiency coefficient of 0
    indicates that the model predictions are as accurate as the mean of the
    observed data, while a Nash-Sutcliffe model efficiency coefficient of -1
    indicates that the observed mean is as good as the model predictions.

    """
    #Je calcule mon Nash sur les debits deversées
    New_table_spill_flow= []
    New_table_spill_date= []
    
    #Je selectionne les debits qui correspondent au memes durées 
    for i in range(len(List_period_dates_observed)):
        for j in range(len(List_period_dates_simulated)):      
        #if simulations date are equal to obs so i take the flow that i will compare with nash
            if List_period_dates_observed[i]== List_period_dates_simulated[j]:
                New_table_spill_flow.append( List_period_flow_simulated[j])
                New_table_spill_date.append( List_period_dates_simulated[j]) # just to check if date are the same 
    #NASH  
    Numerateur=[]
    Denominateur=[]
    Moyenne=[]
    
    if not List_period_flow_observed: #si notre liste est vide
        Nash=0
    else: 
        Moyenne= statistics.mean(List_period_flow_observed)
    
        #Petit for pour faire la soustraction de chaque membre
        for i in range(len(List_period_flow_observed)):
            Numerateur.append((List_period_flow_observed[i] - New_table_spill_flow[i])**2)
            Denominateur.append((List_period_flow_observed[i] - Moyenne)**2)
        
        Numerateur= sum(Numerateur)
        Denominateur=  sum(Denominateur)
        
        if Denominateur ==0:
            Nash=0
        else: 
            Nash= 1- (Numerateur/Denominateur)

    
    #Just details 
    Nash= round(Nash,2)

    return (Nash)

def USE_PERIOD_rain(rain_file,rain_time_col_name,rain_intensity_col_name,
               observations_file,obs_time_col_name,obs_flow_col_name,obs_weir_col_name,
               starting_date,ending_date,dt):    

    """
    This function takes a rain file and an observations file and returns a couple of lists (rain_time,intensity_period) 
    and a pandas period (full_study_period). The first list contains the dates of the rain data during the given period, 
    the second list contains the associated intensities and the third object is a pandas period representing the full 
    time list during the study period following the given time step.

    Parameters
    ----------
    rain_file : string
        The path to the rain data file.
    rain_time_col_name : string
        The column name of the date in the rain file.
    rain_intensity_col_name : string
        The column name of the intensity in the rain file.
    observations_file : string
        The path to the observations data file.
    obs_time_col_name : string
        The column name of the date in the observations file.
    obs_flow_col_name : string
        The column name of the flow in the observations file.
    obs_weir_col_name : string
        The column name of the weir in the observations file.
    starting_date : string
        The starting date of the period in the format '%Y-%m-%d %H:%M:%S'.
    ending_date : string
        The ending date of the period in the format '%Y-%m-%d %H:%M:%S'.
    dt : string
        The time step in minutes.

    Returns
    -------
    list of datetime, list of float, pd period
        The list of dates of the rain data during the given period, the list of associated intensities and the full time list during the study period.
    """
    starting_date = datetime.strptime(starting_date, '%Y-%m-%d %H:%M:%S')   #Conversion to datetime.datetime
    ending_date = datetime.strptime(ending_date, '%Y-%m-%d %H:%M:%S')       #Conversion to datetime.datetime
    
    #---------------------------------------FULL_STUDY_PERIOD---------------------------------------
    
    full_study_period = []      #Initialization of a list to store the full time list during the study period
    
    #Generates the full time list from the beginning to the ending following the time step
    dt=str(dt)+"min"
    full_study_period = pd.date_range(start= starting_date, end= ending_date, freq= dt)
    
    #---------------------------------------------RAIN---------------------------------------------
    
    #Selects the data from the rain file
    rain = pd.read_csv(rain_file, delimiter=';')            #This reads the rain file
    rain_date = rain[rain_time_col_name].values             #Takes the values of the column called 'Date TU'
    rain_intensity = rain[rain_intensity_col_name].values   #Takes the values of the column called 'mm/min'
    
    for i in range(len(rain_date)):
        rain_date[i] = datetime.strptime(rain_date[i],'%d/%m/%Y %H:%M')     #Conversion to datetime.datetime

    rain_time = []              #Initialization of a list to store the studied period of time in the rain file
    intensity_period = []       #Initialization of a list to store the rain intensity associated to the rain_time
    
    #Taking only the time and the intensity during the study period
    for i in range(len(rain_date)):
        if starting_date <= rain_date[i] and ending_date >= rain_date[i]:
            intensity_period.append(rain_intensity[i])      #Considers the intensities only during the study period
            rain_time.append(rain_date[i])                  #Considers the rain time only during the study period
            
            
    return rain_time,intensity_period, full_study_period

def USE_PERIOD_observed(rain_file,rain_time_col_name,rain_intensity_col_name,
               observations_file,obs_time_col_name,obs_flow_col_name,obs_weir_col_name,
               starting_date,ending_date,dt):    
    
    
    """
    Processes observation data and generates lists of timestamps, flow, and weir measurements
    during a specified period.

    This function reads observation data from a CSV file, filters the data according to a given
    time period, and returns lists of timestamps, flow measurements, and weir measurements that
    fall within the specified period. It also generates a full study period timeline based on the
    given time frequency.

    Parameters
    ----------
    rain_file : string
        The path to the rain data file.
    rain_time_col_name : string
        The column name of the date in the rain file.
    rain_intensity_col_name : string
        The column name of the intensity in the rain file.
    observations_file : string
        The path to the observations data file.
    obs_time_col_name : string
        The column name of the date in the observations file.
    obs_flow_col_name : string
        The column name of the flow in the observations file.
    obs_weir_col_name : string
        The column name of the weir in the observations file.
    starting_date : string
        The starting date of the period in the format '%Y-%m-%d %H:%M:%S'.
    ending_date : string
        The ending date of the period in the format '%Y-%m-%d %H:%M:%S'.
    dt : string
        The time step in minutes.

    Returns
    -------
    list of datetime, list of float, list of float, pd.DatetimeIndex
        The list of dates during the given period, the list of observed flow values, 
        the list of observed weir values, and the full study period timeline.
    """

    starting_date = datetime.strptime(starting_date, '%Y-%m-%d %H:%M:%S')   #Conversion to datetime.datetime
    ending_date = datetime.strptime(ending_date, '%Y-%m-%d %H:%M:%S')       #Conversion to datetime.datetime
    
    #---------------------------------------FULL_STUDY_PERIOD---------------------------------------
    
    full_study_period = []      #Initialization of a list to store the full time list during the study period
    
    #Generates the full time list from the beginning to the ending following the time step
    dt=str(dt)+"min"
    full_study_period = pd.date_range(start= starting_date, end= ending_date, freq= dt)
    
        
    #---------------------------------------------OBSERVATIONS---------------------------------------------
    
    #Selects the data from the observation file
    observations = pd.read_csv(observations_file, delimiter=';',low_memory=False)   #This reads the observations file
    observations_date = observations[obs_time_col_name].values                      #Takes the values of the column called 'Date'
    observations_flow = observations[obs_flow_col_name].values                      #Takes the values of the column called 'Debit [m3/s]'
    observations_weir = observations[obs_weir_col_name].values                      #Takes the values of the column called 'Debit dev [m3/s]'
    
    for i in range(len(observations_date)):
        observations_date[i] = datetime.strptime(observations_date[i],'%Y/%m/%d %H:%M')     #Conversion to datetime.datetime
        
    obs_time = []       #Initialization of a list to store the studied period of time in the observations file
    obs_flow = []       #Initialization of a list to store the observed flow associated to each time step in the studied period
    obs_weir = []
    
    #Taking only the time and the intensity during the study period
    for i in range(len(observations_date)):
        if starting_date <= observations_date[i] and ending_date >= observations_date[i]:
            obs_time.append(observations_date[i])       #Considers the observations time only during the study period
            obs_flow.append(observations_flow[i])       #Considers the observed flow only during the study period
            obs_weir.append(observations_weir[i])       #Considers the observed weir only during the study period
        
    return  obs_time, obs_flow, obs_weir, full_study_period

def LINEAR_RESERVOIR (K,length_pipe,catchment_surface,p_imp_surface,slope_pipe,dt,Q_up):
    
    """
    Computes the flow at the outlet of a linear reservoir.

    Parameters
    ----------
    K : float
        The time constant of the linear reservoir in minutes.
    length_pipe : float
        The length of the pipe in meters.
    catchment_surface : float
        The surface of the catchment in square meters.
    p_imp_surface : float
        The impervious surface of the catchment in square meters.
    slope_pipe : float
        The slope of the pipe in meters per meters.
    dt : float
        The time step in minutes.
    Q_up : list of float
        The flow at the inlet of the linear reservoir in m3/s.

    Returns
    -------
    list of float
        The flow at the outlet of the linear reservoir in m3/s.
    """
    K = K #There is a lag time.
    #The C1 and C2 coefficients of the linear reservoir method are generated.
    C1= math.exp((-dt)/K)                     #K and dt MUST be in minutes.
    C2= 1-C1
    
    Q_down=[0 for i in range(len(Q_up))]    #The Q_down list is filled with 0 in all the time length.
    Q_down[0]= C2 * Q_up[0]                      #This is the initial condition for the linear reservoir method. Main hypothesis.
    
    #The linear reservoir method is executed.
    for i in range(len(Q_up)-1):
        Q_down[i+1]= C1*Q_down[i]+ C2*Q_up[i+1]
        


    return Q_down

def Muskingum (x_msg_jeux, length_pipe,slope_pipe,dt,Q_up,
               q_max_m3_s, section_pipe_m2):
    
    
    """
    Computes the flow at the outlet of a pipe using the Muskingum method.

    Parameters
    ----------
    x_msg_jeux : float
        The weighting factor of the Muskingum method.
    length_pipe : float
        The length of the pipe in meters.
    slope_pipe : float
        The slope of the pipe in meters per meters.
    dt : float
        The time step in minutes.
    Q_up : list of float
        The flow at the inlet of the linear reservoir in m3/s.
    q_max_m3_s : float
        The maximum flow that can flow through the pipe in m3/s.
    section_pipe_m2 : float
        The section of the pipe in square meters.

    Returns
    -------
    list of float
        The flow at the outlet of the linear reservoir in m3/s.
    """
    x= x_msg_jeux
    #Delta t = dt
    dt= dt*60 #[min*60s]
    Dx_m = length_pipe #delta(x)
    K= Dx_m/ (0.8*0.8*(q_max_m3_s)/section_pipe_m2)
     
    # print("k")
    # print(K)
    
    C1=  (2*K*x + dt) / (2*K*(1-x) + dt) 
    # print("c1")
    # print(C1)             
    C2=  (dt - 2*K*x) / (2*K*(1-x) + dt) 
    # print(C2)
    C3=   (2*K*(1-x) - dt) / (2*K*(1-x) + dt)
    # print(C3)
    
    Q_down=[0 for i in range(len(Q_up))]    #The Q_down list is filled with 0 in all the time length.
    Q_down[0]= Q_up[0]                       #This is the initial condition for the linear reservoir method. Main hypothesis.
    
    #The linear reservoir method is executed.
    for i in range(len(Q_up)-1):
        Q_down[i+1]= C1*Q_up[i]+ C2*Q_up[i+1] + C3*Q_down[i]
    
    #print("diff entrée-sortie")
    #print(sum(Q_up)-sum(Q_down)) 
   
    return Q_down
def OVERFLOW (law, Q_down, full_study_period, Q_lim, threshold_law):

    """
    Computes the flow at the weir using a threshold law or the geometry of the weir.

    Parameters
    ----------
    law : str
        A string indicating whether a threshold law is used ('yes') or not ('no').
    Q_down : list of float
        The flow at the outlet of the linear reservoir in m3/s.
    full_study_period : list of datetime
        The full period of time of the study in datetime format.
    Q_lim : float
        The maximum flow that can flow through the pipe in m3/s.
    threshold_law : str
        A string containing the equation of the threshold law in terms of Q.

    Returns
    -------
    Q_weir : list of float
        The flow at the outlet of the linear reservoir in m3/s.
    spill_dates : list of datetime
        The list of dates on which there was an overflow.
    num_spills : int
        The number of days with overflow.
    """
    spill_dates = []
    Q_weir = [0 for i in range(len(full_study_period))]
    
    #If there is a threshold law, then we apply it.
    if law == 'yes':
        
        #At this point we will define the full list of overflows at every moment of the full study period.
        spill_dates_list=[]
        for i in range(len(Q_down)):
            Q = Q_down[i]
            
            if Q >= Q_lim:
                Q_weir[i] = eval(threshold_law)  # The equation is written in terms of Q.
                
                #If there is an overflow, we store the date
                spill_dates_list.append(full_study_period[i])

        #The dates cannot be counted more than once.
        if len(spill_dates_list)>0:
            spill_dates.append(spill_dates_list[0])
            for i in range(1,len(spill_dates_list)):
                if spill_dates_list[i].day != spill_dates_list[i-1].day:
                    spill_dates.append(spill_dates_list[i])

        #We count the number of days with spill. No matter the amount of spills per day, it is counted as only one.
        num_spills = len(spill_dates)

    #If there is NO threshold law, the geometry is asked.
    if law == 'no':
        Q_weir = "Geometry needed to evaluate if there is or if there is no overflow"
        spill_dates = "Geometry needed to evaluate the overflow dates"
        num_spills = "Geometry needed to evaluate the number of overflow"

    return Q_weir, spill_dates, num_spills