import cloudscraper
import pandas as pd
import time
import sys
import os

def check_url_redirect(url):
    """
    Checks for redirects of a given URL, bypassing Cloudflare.
    Returns the redirection behavior and a remark.
    """
    scraper = cloudscraper.create_scraper()
    
    redirection_behaviour = ""
    remark = "No redirection occurred"
    redirect_count = 0
    final_status = ""
    
    try:
        # Use allow_redirects=True to follow redirects and get the history
        response = scraper.get(url, allow_redirects=True, timeout=10)
        final_status = response.status_code
        
        history = response.history
        if history:
            redirect_count = len(history)
            
            # Build the redirection behaviour string
            for i, redirect_response in enumerate(history):
                redirect_url = redirect_response.url
                status_code = redirect_response.status_code
                
                if redirection_behaviour:
                    redirection_behaviour += ", "
                
                redirection_behaviour += f"Redirect {i+1}: {redirect_url} ({status_code})"
            
            # Append the final URL to the behaviour string
            if redirection_behaviour:
                redirection_behaviour += f", Final URL: {response.url} ({final_status})"
            
            # Build the remark string
            remark = f"Has {redirect_count} redirection(s) with last status {final_status}"
            
        else:
            final_status = response.status_code
            
            if final_status == 403:
                redirection_behaviour = "Blocked by Cloudflare"
                remark = "Access denied, likely due to Cloudflare Bot Protection"
            
    except Exception as e:
        redirection_behaviour = "Error during request"
        remark = f"An error occurred: {e}"
        final_status = "N/A"
        
    return redirection_behaviour, remark, final_status

# --- Main Script ---
if __name__ == "__main__":
    # Check if a file name is provided as a command-line argument
    if len(sys.argv) < 2:
        print("Usage: python check_urls.py <input_file.csv>")
        sys.exit(1)

    # Get the input file name from the command-line argument
    input_file = sys.argv[1]

    # Get the directory and base name of the input file
    input_dir = os.path.dirname(input_file)
    input_file_name = os.path.basename(input_file)

    # Construct the output file path in the same directory with the "updated_" prefix
    output_file_name = f"updated_{input_file_name}"
    output_file = os.path.join(input_dir, output_file_name)

    try:
        # Read the input CSV file
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
        sys.exit(1)
    
    # Add new columns to the DataFrame
    df["ACTUAL REDIRECTION BEHAVIOUR"] = ""
    df["REMARK"] = ""
    df["ACTUAL FINAL STATUS"] = ""
    
    # Iterate through each row and check the URL
    for index, row in df.iterrows():
        url = row["PAGE URL"]
        print(f"Checking URL {index + 1}/{len(df)}: {url}")
        
        redirection_behaviour, remark, final_status = check_url_redirect(url)
        
        df.loc[index, "ACTUAL REDIRECTION BEHAVIOUR"] = redirection_behaviour
        df.loc[index, "REMARK"] = remark
        df.loc[index, "ACTUAL FINAL STATUS"] = final_status
        
        time.sleep(1) # Add a delay to be polite to the server
        
    # Save the updated DataFrame to a new CSV file
    df.to_csv(output_file, index=False)
    
    print(f"\nProcess finished. A new file named '{output_file_name}' has been created in the same directory as the input file.")