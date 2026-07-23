import tweepy
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Store, Product

def get_twitter_client():
    try:
        client = tweepy.Client(
            consumer_key=settings.TWITTER_API_KEY,
            consumer_secret=settings.TWITTER_API_SECRET,
            access_token=settings.TWITTER_ACCESS_TOKEN,
            access_token_secret=settings.TWITTER_ACCESS_TOKEN_SECRET
        )
        return client
    except Exception as e:
        print(f"Twitter client initialization failed: {e}")
        return None


@receiver(post_save, sender=Store)
def tweet_new_store(sender, instance, created, **kwargs):
    if created:
        client = get_twitter_client()
        if client:
            tweet = f"New Store Alert!\n\n{instance.name}\n{instance.description}\n\nCheck it out on our e-commerce platform!"
            try:
                response = client.create_tweet(text=tweet)
                print(f"Tweeted new store: {instance.name}")
            except Exception as e:
                print(f"Failed to tweet store: {e}")


@receiver(post_save, sender=Product)
def tweet_new_product(sender, instance, created, **kwargs):
    if created and instance.store:
        client = get_twitter_client()
        if client:
            tweet = f"New Product Added!\n\n{instance.store.name} just launched:\n{instance.name}\nR{instance.price}\n\n{instance.description[:120]}..."
            try:
                response = client.create_tweet(text=tweet)
                print(f"✅ Tweeted new product: {instance.name}")
            except Exception as e:
                print(f"Failed to tweet product: {e}")