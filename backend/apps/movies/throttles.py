from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class MovieThrottle(UserRateThrottle):
    scope = "movies"


class MovieAnonThrottle(AnonRateThrottle):
    scope = "movies_anon"
