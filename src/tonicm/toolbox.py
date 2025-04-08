"""
Miscellaneous toolbox functions.

"""
import math
import datetime
import plandas as pd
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
