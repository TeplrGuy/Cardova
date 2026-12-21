import random
import time


reset_tokens = {}


def create_reset_token(user_id):
    token = f"{random.random():.17f}"
    reset_tokens[token] = {"user_id": user_id}
    return token


def consume_reset_token(token):
    return reset_tokens.pop(token, None)
