"""
Created on Tue Dec 14 15:17:11 2021

@author: vamontoyaco
"""
import math 
import copy 

#%%
#### 1 STEP:  I will sum all the hydrograph comming from the differents catchements

# List of flows need no have the same size
def SUM_Flow(*List_of_flows):
    # I create my list of flow with 0 same size that the list of flow of every catchment
    Sum_of_flows = [0 for i in range(len(List_of_flows[0]))]
    # For every list of flow i will take the flow
    # I will be the number of list you have
    for i in List_of_flows  :
        for j in range(len(i)) :
            Sum_of_flows[j]= i[j] + Sum_of_flows[j]

    return Sum_of_flows


'''# Exercice pour tester ta function
Q1 = [0, 1, 2, 3, 4, 5]
Q3 = [0, 0, 0, 0, 0, 0]
Q4 = [1, 1, 1, 1, 1, 1]
Q5 = [1, 1, 1, 1, 1, 1]

un = SUM_Flow(Q1)
deux = SUM_Flow(Q1, Q3)
trois= SUM_Flow(Q1, Q3, Q4, Q5)
'''
#%%
### 2nd STEP: I will use my transport function for the sum of all the hydrograph 

def Transfer_Function (decision,lag_time, Length_pipe, Surface_catchement,Imp_Coef, Slope_pipe , dt , upstream_flow , upstream_time ) :
    
    if decision == "oui":
        K= lag_time
        #return upstream_flow , upstream_time , K
    
    else: 
        K= 0.50*(Surface_catchement**(-0.0076))*(Imp_Coef**(-0.512))*(Slope_pipe**(-0.401))*Length_pipe**(0.608)
        
    C1= math.exp(-dt/K)
    C2= 1-C1
    
    dowstream_pipe_flow=[0 for i in range(len(upstream_flow))]
    dowstream_pipe_flow[0]= C2 * upstream_flow [0]
    
    for i in range(1,len(upstream_flow)):
        dowstream_pipe_flow[i]= C1*dowstream_pipe_flow[i-1]+ C2*upstream_flow [i]
      
    dowstream_pipe_time = copy.copy(upstream_time)
    
    return dowstream_pipe_flow , dowstream_pipe_time , K

 ## 2 RL ========================================================================   
def Transfer_Function_2RL (decision,lag_time1,lag_time2, Length_pipe, Surface_catchement,Imp_Coef, Slope_pipe , dt , upstream_flow , upstream_time ) :
    
    if decision == "oui":
        K= lag_time1
        #return upstream_flow , upstream_time , K
    
    else: 
        K= 0.50*(Surface_catchement**(-0.0076))*(Imp_Coef**(-0.512))*(Slope_pipe**(-0.401))*Length_pipe**(0.608)
        
    C1= math.exp(-dt/(K/2))
    C2= 1-C1
    
    #je passe par le premier RL
    dowstream_pipe_flow_1RL=[0 for i in range(len(upstream_flow))]
    dowstream_pipe_flow_1RL[0]= upstream_flow [0]
    
    for i in range(len(upstream_flow)-1):
        dowstream_pipe_flow_1RL[i+1]= C1*dowstream_pipe_flow_1RL[i]+ C2*upstream_flow [i+1]
    
    #J'utilise mon deuxieme Lagtime    
    K= lag_time2
    C1= math.exp(-dt/(K/2))
    C2= 1-C1
    
    #je passe par le deuxieme RL
    dowstream_pipe_flow_2RL=[0 for i in range(len(upstream_flow))]
    dowstream_pipe_flow_2RL[0]= dowstream_pipe_flow_1RL [0]
    
    for i in range(len(upstream_flow)-1):
        dowstream_pipe_flow_2RL[i+1]= C1*dowstream_pipe_flow_2RL[i]+ C2*dowstream_pipe_flow_1RL[i+1]    
    
    dowstream_pipe_time = copy.copy(upstream_time)

    return dowstream_pipe_flow_2RL , dowstream_pipe_time , K    

 ## 3 RL ========================================================================   
def Transfer_Function_3RL (decision,lag_time, Length_pipe, Surface_catchement,Imp_Coef, Slope_pipe , dt , upstream_flow , upstream_time ) :
    
    if decision == "oui":
        K= lag_time
        #return upstream_flow , upstream_time , K
    
    else: 
        K= 0.50*(Surface_catchement**(-0.0076))*(Imp_Coef**(-0.512))*(Slope_pipe**(-0.401))*Length_pipe**(0.608)
    
        
    C1= math.exp(-dt/(K/3))
    C2= 1-C1
    
    #je passe par le premier RL
    dowstream_pipe_flow_1RL=[0 for i in range(len(upstream_flow))]
    dowstream_pipe_flow_1RL[0]= upstream_flow [0]
    
    for i in range(len(upstream_flow)-1):
        dowstream_pipe_flow_1RL[i+1]= C1*dowstream_pipe_flow_1RL[i]+ C2*upstream_flow [i+1]
        
    #je passe par le deuxieme RL
    dowstream_pipe_flow_2RL=[0 for i in range(len(upstream_flow))]
    dowstream_pipe_flow_2RL[0]= dowstream_pipe_flow_1RL [0]
    
    for i in range(len(upstream_flow)-1):
        dowstream_pipe_flow_2RL[i+1]= C1*dowstream_pipe_flow_2RL[i]+ C2*dowstream_pipe_flow_1RL[i+1]    

    #je passe par le troisieme RL
    dowstream_pipe_flow_3RL=[0 for i in range(len(upstream_flow))]
    dowstream_pipe_flow_3RL[0]= dowstream_pipe_flow_2RL [0]
    
    for i in range(len(upstream_flow)-1):
        dowstream_pipe_flow_3RL[i+1]= C1*dowstream_pipe_flow_3RL[i]+ C2*dowstream_pipe_flow_2RL[i+1]      
    
    dowstream_pipe_time = copy.copy(upstream_time)
    

    return dowstream_pipe_flow_3RL , dowstream_pipe_time , K    

 ## n RL ========================================================================   
def Transfer_Function_nRL (n,decision,lag_time, Length_pipe, Surface_catchement,Imp_Coef, Slope_pipe , dt , upstream_flow , upstream_time ) :
     
     if decision == "oui":
         K= lag_time
         #return upstream_flow , upstream_time , K
     
     else: 
         K= 0.50*(Surface_catchement**(-0.0076))*(Imp_Coef**(-0.512))*(Slope_pipe**(-0.401))*Length_pipe**(0.608)
     
         
     C1= math.exp(-dt/(K/n))
     C2= 1-C1
     
     #je passe par le premier RL
     dowstream_pipe_flow_nRL=[0 for i in range(len(upstream_flow))]
     dowstream_pipe_flow_nRL[0]= upstream_flow [0]
     
     
     for i in range(len(upstream_flow)-1):
         dowstream_pipe_flow_nRL[i+1]= C1*dowstream_pipe_flow_nRL[i]+ C2*upstream_flow [i+1]
         
     #je fais tout les RL que je veux tant que n >1
     if n >1: 
         for i in range(0,n-1): #pour tout les n de 1 à n-1 car 0 est deja fait
             dowstream_pipe_flow_precedent = dowstream_pipe_flow_nRL
             dowstream_pipe_flow_nRL=[0 for k in range(len(dowstream_pipe_flow_precedent))]
             dowstream_pipe_flow_nRL[0]= upstream_flow [0]
             
             for j in range(len(upstream_flow)-1):
                dowstream_pipe_flow_nRL[j+1]= C1*dowstream_pipe_flow_nRL[j]+ C2*dowstream_pipe_flow_precedent [j+1]
                
             dowstream_pipe_flow_precedent=[]
   
     
     dowstream_pipe_time = copy.copy(upstream_time)
     

     
     return dowstream_pipe_flow_nRL , dowstream_pipe_time , K 