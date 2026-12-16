
import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Electronics Server")

API_URL = "https://681444af225ff1af16285b31.mockapi.io/electronicapi"


@mcp.tool()
def get_all_electronics():

    """Get all electronics products from API."""

    response = requests.get(API_URL)

    return response.json()


@mcp.tool()
def get_electronics_by_id(product_id: str):

    """Get electronics product by ID."""

    response = requests.get(f"{API_URL}/{product_id}")

    return response.json()


@mcp.tool()
def search_electronics(category: str):

    """Search electronics products by category."""

    response = requests.get(API_URL)

    products = response.json()

    result = [
        product for product in products
        if product.get("category", "").lower() == category.lower()
    ]

    return result



# python in build special character 
#langchain = mcp server - tool access 
# own file start
#_init_ own file 
# import = and ==  compare  
if __name__ == "__main__":
    mcp.run(transport="stdio")

# furniture all data- langhchain - mcp client req - mcp 
# mcp.run = condistion  //transport  
#langchain file =agent = mcp client 
#tool = output 
#docstring   """    this {n} rolw       """"
# = FAStmcp =inializ 
#tool -mco server 
#run -start 
# jupy=local mcp server complex 
#10-12 line code // local set //live 
#inialization 