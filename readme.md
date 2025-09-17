1. Set the env variables
2. In spotify portal set the redirect_url as http://127.0.0.1:8000/api/v1/auth/callback/spotify
3. Yutube and postgres variables are not used 
4. python -m venv venv
5. windows `venv/Scripts/activate` | linux `source/venv/bin/activate`
6. `pip install -r requirements.txt`  
7. `uvicorn app.main:app --reload `
8. Go to 'http://localhost:8001/api/v1/auth/login/spotify' and login with your account
9. After get a success message go to mongo and copy the provider_id of your account
10. Go to `http://127.0.0.1:8000/docs#/Game%20Data/get_random_tracks_for_game_api_v1_data_game_random_tracks_get` and fill with the provider id and the numer of songs