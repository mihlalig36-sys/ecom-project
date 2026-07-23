import tweepy

API_KEY = 'TdR6eLxeuGCZd2Zla1AcwPwnQ'
API_SECRET = 'NLOoJGe7iWAjx1LrpHy9N9KjQrlyiDcBSicefE71inlBjySB12'
ACCESS_TOKEN = '1343536400386416640-561spdYwo5WM2lJmw8nMmj42Oh6O2j'
ACCESS_TOKEN_SECRET = 'NVpRuZZTmoADW5OJHZQqez5di07Sqxuocu18tYA8tu1pa'

print("Testing Twitter connection...")

try:
    client = tweepy.Client(
        consumer_key=API_KEY,
        consumer_secret=API_SECRET,
        access_token=ACCESS_TOKEN,
        access_token_secret=ACCESS_TOKEN_SECRET
    )
    me = client.get_me()
    print("SUCCESS! Connected as @", me.data.username)
except Exception as e:
    print("ERROR:", str(e))