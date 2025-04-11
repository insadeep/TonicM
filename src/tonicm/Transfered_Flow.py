"""
This code takes a flow list and transfers it through a pipe by using the linear reservoir method.
"""
from tonicm import toolbox

#%%Only with linear reservoirs. 
#Here i simplify the flowpath of the water and i made the flowpath pass through a simplified pipe 
#The linear reservoir only represents the runoff in the surface 

def TRANSFERED_FLOW(num_SBVs,flow,pipe_order,num_pipes,
                    decision,K,length_pipe,catchment_surface,p_imp_surface,slope_pipe,dt):
    
    Q_down = []      #This initializes an empty list to be filled with the flow downstream.
    K_list =[]
    
    for i in range(num_SBVs):
        Q_down_list=flow[i]
        sum_lenght_pipes=0
        sum_pente=0
        #This takes the upstream flow as the entry for the first pipe.
        
        #This is the procedure if there is only one pipe.
        if type(pipe_order[i])==int:
            
            for k in range(num_pipes):
                if pipe_order[i]==k:
                        sum_lenght_pipes=+  length_pipe[k]
                        sum_pente =+ slope_pipe[k]*100
                    
            Q_down_list, lag = toolbox.LINEAR_RESERVOIR(decision[k],K[k],sum_lenght_pipes,catchment_surface[i],
                                                               p_imp_surface[i],(sum_pente/k) ,dt,Q_down_list)
        #When there is more than one pipe.
        else:
            
            for j in range(len(pipe_order[i])):
                for k in range(num_pipes):
                    if pipe_order[i][j]==k:
                        sum_lenght_pipes=+  length_pipe[k]
                        sum_pente =+ slope_pipe[k]  *100                      
                        
                Q_down_list, lag = toolbox.LINEAR_RESERVOIR(decision[k],K[k],sum_lenght_pipes,catchment_surface[i],
                                                                   p_imp_surface[i],(sum_pente/k),dt,Q_down_list)
        #This last part takes the outflow of one pipe as the inflow for the next one until the ending of the system where the result is the final downstream flow.
                      
        #It finally takes the last downstream flow. It is the flow at the outflow of the whole system.
        
        Q_down.append(Q_down_list)
        K_list.append(lag)
        
    return Q_down, K_list
#%%
def TRANSFERED_FLOW_KRII(num_SBVs,flow,pipe_order,num_pipes,
                        decision,K,length_pipe,catchment_surface,p_imp_surface,slope_pipe,dt):
        
        Q_down = []      #This initializes an empty list to be filled with the flow downstream.
        
        for i in range(num_SBVs):
            Q_down_list=flow[i]
    
            Q_down_list = toolbox.LINEAR_RESERVOIR(decision[i],K[i],length_pipe[i],catchment_surface[i],
                                               p_imp_surface[i],slope_pipe[i],dt,Q_down_list)
    
     
            Q_down.append(Q_down_list)
        return Q_down


#Combine the linear reservoir with the muskingum model
#the first pipe usually is the flow path in the surface ===> Linear reservoir 
#The other pipes are network pipes, so we will use the muskingum approach 


#%%
def TRANSFERED_FLOW_Rl_SURFACE( num_SBVs, flow,pipe_order, num_pipes,
                                        K, length_pipe, q_max_m3_s, section_pipe_m2,
                                        catchment_surface, p_imp_surface, slope_pipe, dt):   
    Q_down = []      #This initializes an empty list to be filled with the flow downstream.
    K_list =[]
    
    for i in range(num_SBVs):
        Q_down_list=flow[i]

        #This takes the upstream flow as the entry for the first pipe.
        
        #This is the procedure if there is only one pipe. So we do a linear reservoir
        if type(pipe_order[i])==int:          
            for k in range(num_pipes):
                if pipe_order[i]==k:
                    # print("premier conduite RL ")
                    # print(pipe_order[i])
                    Q_down_list = toolbox.LINEAR_RESERVOIR(K[i],length_pipe[k],catchment_surface[i],
                                                               p_imp_surface[i],slope_pipe[k],dt,Q_down_list)
                    
        #When there is more than one pipe. 
        #The first on is a linear réservoir
        #The others are muskingum
        else:
            
            for j in range(len(pipe_order[i])):
                for k in range(num_pipes):
                    if pipe_order[i][j]==k:
                        if j==0: 
                            # print("premier conduite RL ")
                            # print(pipe_order[i][j])
                            Q_down_list = toolbox.LINEAR_RESERVOIR(K[i],length_pipe[k],catchment_surface[i],
                                                                         p_imp_surface[i],slope_pipe[k],dt,Q_down_list)
                            
                        else: 
                           
                            # print("No MSG")
                            # print(pipe_order[i][j])
                            Q_down_list=Q_down_list
                            
                                 
        #This last part takes the outflow of one pipe as the inflow for the next one until the ending of the system where the result is the final downstream flow.                     
        #It finally takes the last downstream flow. It is the flow at the outflow of the whole system.        
        Q_down.append(Q_down_list)
  
    return Q_down
#%%
def TRANSFERED_FLOW_Rl_KRII( num_SBVs, flow,pipe_order, num_pipes,
                                        K, length_pipe, q_max_m3_s, section_pipe_m2,
                                        catchment_surface, p_imp_surface, slope_pipe, dt):
    
    Q_down = []      #This initializes an empty list to be filled with the flow downstream.
    K_list =[]
    
    for i in range(num_SBVs):
        Q_down_list=flow[i]

        #This takes the upstream flow as the entry for the first pipe.
        
        #This is the procedure if there is only one pipe. So we do a linear reservoir
        if type(pipe_order[i])==int:          
            for k in range(num_pipes):
                if pipe_order[i]==k:
                    # print("premier conduite RL - KRII")
                    # print(pipe_order[i])
                    
                    Q_down_list = toolbox.LINEAR_RESERVOIR(K[i],length_pipe[k],catchment_surface[i],
                                                               p_imp_surface[i],slope_pipe[k],dt,Q_down_list)
        #When there is more than one pipe. 
        #The first on is a linear réservoir
        #The others are muskingum
        else:           
            for j in range(len(pipe_order[i])):
                for k in range(num_pipes):
                    if pipe_order[i][j]==k:
                        if j==0: 
                            Q_down_list = toolbox.LINEAR_RESERVOIR(K[i],length_pipe[k],catchment_surface[i],
                                                                         p_imp_surface[i],slope_pipe[k],dt,Q_down_list)
                        else: 
                           
                            Q_down_list=Q_down_list
         
        #This last part takes the outflow of one pipe as the inflow for the next one until the ending of the system where the result is the final downstream flow.                     
        #It finally takes the last downstream flow. It is the flow at the outflow of the whole system.        
        Q_down.append(Q_down_list)     
    return Q_down

#%%
def TRANSFERED_FLOW_MSKG_SURFACE( num_SBVs, flow,pipe_order, num_pipes,
                                        x_msg_jeux, length_pipe, q_max_m3_s, section_pipe_m2,
                                         slope_pipe, dt):   
    Q_down = []      #This initializes an empty list to be filled with the flow downstream.
    K_list =[]
    
    for i in range(num_SBVs):
        Q_down_list=flow[i]

        #This takes the upstream flow as the entry for the first pipe.
        
        #This is the procedure if there is only one pipe. So we do a linear reservoir
        if type(pipe_order[i])==int:          
            for k in range(num_pipes):
                if pipe_order[i]==k:
                    # print("premier conduite RL - No RL")
                    # print(pipe_order[i])
                    Q_down_list=Q_down_list

        #When there is more than one pipe. 
        #The first on is a linear réservoir
        #The others are muskingum
        else:
            
            for j in range(len(pipe_order[i])):
                for k in range(num_pipes):
                    if pipe_order[i][j]==k:
                        if j==0: 
                            Q_down_list=Q_down_list
         
                            
                        else: 
                           
                            # print("MSG")
                            # print(pipe_order[i][j])
                            Q_down_list = toolbox.Muskingum(x_msg_jeux,length_pipe[k],slope_pipe[k],dt,Q_down_list, q_max_m3_s[k], section_pipe_m2[k])
                                                             
        #This last part takes the outflow of one pipe as the inflow for the next one until the ending of the system where the result is the final downstream flow.                     
        #It finally takes the last downstream flow. It is the flow at the outflow of the whole system.        
        Q_down.append(Q_down_list)       
    return Q_down

