'''
Copyright 2020 Flexera Software LLC
See LICENSE.TXT for full license text
SPDX-License-Identifier: MIT

Author : sgeary  
Created On : Sun Aug 16 2020
File : get_delta_inventory_from_last_scan.py
'''
import logging
import requests

logger = logging.getLogger(__name__)

#------------------------------------------------------------------------------------------#
def get_delta_inventory_from_last_scan(baseURL, projectID, authToken):
    logger.info("Entering get_delta_inventory_fromLastScan")
    APIOPTIONS = ""
    projectInventory = get_delta_inventory_from_last_scan_with_options(baseURL, projectID, authToken, APIOPTIONS)
    return projectInventory


def get_delta_inventory_from_last_scan_with_inventory_updated_type_all(baseURL, projectID, authToken):
    logger.info("Entering get_delta_inventory_from_last_scan_with_inventory_updated_type_all")
    #if type == "ALL" :
    APIOPTIONS = "&inventoryUpdatedType=All"
    #elif type == ""

    projectInventory = get_delta_inventory_from_last_scan_with_options(baseURL, projectID, authToken, APIOPTIONS)
    return projectInventory

#------------------------------------------------------------------------------------------#
def get_delta_inventory_from_last_scan_with_inventory_updated_type_new(baseURL, projectID, authToken):
    logger.info("Entering get_delta_inventory_from_last_scan_with_inventory_updated_type_new")
    APIOPTIONS = "&inventoryUpdatedType=New%20Inventories"
    projectInventory = get_delta_inventory_from_last_scan_with_options(baseURL, projectID, authToken, APIOPTIONS)
    return projectInventory
#------------------------------------------------------------------------------------------#
def get_delta_inventory_from_last_scan_with_inventory_updated_type_modify(baseURL, projectID, authToken):
    logger.info("Entering get_delta_inventory_from_last_scan_with_inventory_updated_type_updated")
    APIOPTIONS = "&inventoryUpdatedType=Updated%20Inventories"
    # projectInventory = get_delta_inventory_from_last_scan_with_options(baseURL, projectID, authToken, APIOPTIONS)
    # return projectInventory
    try:
        projectInventory = get_delta_inventory_from_last_scan_with_options(baseURL, projectID, authToken, APIOPTIONS)
        return projectInventory
    except Exception as e:
        logger.error(f"Error fetching delta inventory: {e}")
        return None

#------------------------------------------------------------------------------------------#
def get_delta_inventory_from_last_scan_with_inventory_updated_type_removed(baseURL, projectID, authToken):
    logger.info("Entering get_delta_inventory_from_last_scan_with_inventory_updated_type_removed")
    APIOPTIONS = "&inventoryUpdatedType=Removed%20Inventories"
    projectInventory = get_delta_inventory_from_last_scan_with_options(baseURL, projectID, authToken, APIOPTIONS)
    return projectInventory
#------------------------------------------------------------------------------------------#
def get_delta_inventory_from_last_scan_with_options(baseURL, projectID, authToken, APIOPTIONS):
    logger.info("Entering get_project_inventory_details_with_options")

    RESTAPI_BASEURL = baseURL + "/codeinsight/api/"
    ENDPOINT_URL = RESTAPI_BASEURL + "project/inventoryDeltaFromLastScan/" + str(projectID) + "?page="
    RESTAPI_URL = ENDPOINT_URL + "1" + APIOPTIONS
    logger.debug("    RESTAPI_URL: %s" %RESTAPI_URL)
    
    headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + authToken} 
       
    ##########################################################################   
    # Make the REST API call with the project data           
    try:
        response = requests.get(RESTAPI_URL, headers=headers)
    except requests.exceptions.RequestException as error:  # Just catch all errors
        logger.error(error)
        return {"error" : error}
        
    
    ###############################################################################
    # We at least received a response from FNCI so check the status to see
    # what happened if there was an error or the expected data
    if response.status_code == 200:
        logger.info("    Project inventory received")
        projectInventory = response.json()
        if "Current-page" in response.headers :
            logger.info(projectInventory, len(projectInventory))

            currentPage = response.headers["Current-page"]
            numPages = response.headers["Number-of-pages"]
            nextPage = int(currentPage) + 1

            while int(nextPage) <= int(numPages):
                RESTAPI_URL = ENDPOINT_URL + str(nextPage) + APIOPTIONS
                logger.debug("    RESTAPI_URL: %s" %RESTAPI_URL)
                response = requests.get(RESTAPI_URL, headers=headers)

                nextPage = int(response.headers["Current-page"]) + 1
                projectInventory["inventoryItems"] += response.json()["inventoryItems"]

            return projectInventory
        # else:
        #     return {"errorMsg": ["No Inventory field in component data"]}
    else:
        logger.error("Response code %s - %s" %(response.status_code, response.text))
        return {"error" : response.text}
# if __name__ == "__main__":
#     baseURL = "http://localhost:8888"
#     apiToken = "eyJhbGciOiJIUzUxMiJ9.eyJzdWIiOiJhZG1pbiIsInVzZXJJZCI6MSwiaWF0IjoxNzM2ODYzNTY1fQ.5sn5JKLc6tKIfTNyjq5Vd_HZ3BHr1Y-m5FNNsBHAM_m1EWJezDnCySE7bpEdGi91d8NPx-oweZI86zPJ5qK-zg"
#     projectId = 407
#     result = get_delta_inventory_from_last_scan(baseURL=baseURL,projectID=projectId,authToken=apiToken)
#     if result is not None:
#         print(result)
#     else:
#         print("No Data Found")