# Japanese Shrines

## How to Develop on Class Server
### Setup
1. Clone the repository:
    ```bash
    git clone git@github.com:Opolis13/japanese_shrines.git
    ```
2. Navigate to the project directory:
    ```bash
    cd japanese_shrines
    ```
3. Create a virtual environment:
    ```bash
    python3 -m venv ./venv
    ```
4. Activate the virtual environment:
    ```bash
    source venv/bin/activate
    ```
5. Install the required packages:
    ```bash
    pip3 install flask-mysqldb
    ```
### Execution
1. Run the Flask server with the following command:
    ```bash
    flask run --host=0.0.0.0 --port=<port_you_like> --debug
    ```
Replace <port_you_like> with the desired port number.  

2. Once the server is running, you can access the application at the following URL:  
`http://classwork.engr.oregonstate.edu:<port_you_like>`
