---
layout: post
title: Location support for Alexa Skills in Java
date: 2019-09-04
tags: [ Alexa ]
---

I wrote [my first tutorial](https://sgitario.github.io/alexa-skills-notes/) about creating an Alexa skill almost a year ago. Recently, I wanted to create a skill that reports the conditions at the nearest beach based on the user's current location. How can we get the user's location? I found several resources, but they were all written in Node.js. Let's use Java 8 instead.

> First of all, we cannot test location services in the Alexa Simulator or on devices that do not support location features.

## 1. Enable Location Permissions in the Skill Developer Console

Go to [the developer console](https://developer.amazon.com/alexa), click **Edit** for your skill, and select **Build > Permissions** to enable the **Location Services** button.

![Alexa Location permission]({{ site.url }}{{ site.baseurl }}/images/alexa-skill-location.png)

Without this permission, your skill cannot ask customers to share their location.

## 2. Update Your AWS Lambda Service

In summary, we check whether the device supports geolocation, then verify that we have permission to access the user's location. Finally, we use the received location or ask the user to enable location services.

```java
private static final String GEO_PERMISSION = "alexa::devices:all:geolocation:read";

@Override
public Optional<Response> handle(HandlerInput input) {
    ResponseBuilder response = input.getResponseBuilder();

    if (deviceSupportsGeolocation(input)) {
        return handleAtCurrentLocation(input, response);
    } else {
        return handleAskForLocation(response);
    }
}

private Optional<Response> handleAskForLocation(ResponseBuilder response) {
    return say("¿Qué playa?", response);
}

private Optional<Response> handleAtCurrentLocation(HandlerInput input, ResponseBuilder response) {
    if (hasGeolocationPermission(input)) {
        return say(getCurrentLocation(input).map(this::searchBeach)
                .orElse("No pudimos obtener tu localización, ¿qué playa?"), response);
    } else {
        askForPermissionIfDenied(response);
        return say("No tenemos permiso para obtener tu localización. Concede el permiso o dinos qué playa.",
                response);
    }
}

private Optional<Response> say(String speechText, ResponseBuilder response) {
    response.withSpeech(speechText).withSimpleCard("Playa", speechText).withReprompt(speechText);
    return response.build();
}

private boolean deviceSupportsGeolocation(HandlerInput input) {
    return input.getRequestEnvelope().getContext().getSystem().getDevice().getSupportedInterfaces()
            .getGeolocation() != null;
}

private boolean hasGeolocationPermission(HandlerInput input) {
    Permissions permissions = input.getRequestEnvelope().getSession().getUser().getPermissions();
    return permissions != null && permissions.getScopes() != null
            && permissions.getScopes().get(GEO_PERMISSION).getStatus() == PermissionStatus.GRANTED;
}

private void askForPermissionIfDenied(ResponseBuilder response) {
    response.withAskForPermissionsConsentCard(Arrays.asList(GEO_PERMISSION));
}

private Optional<Coordinate> getCurrentLocation(HandlerInput input) {
    GeolocationState geo = input.getRequestEnvelope().getContext().getGeolocation();
    return Optional.ofNullable(geo.getCoordinate());
}

private String searchBeach(Coordinate location) {
    // ... we use the OPEN AEMET API here.
}
```

## Summary

This tutorial follows the [official documentation](https://developer.amazon.com/es/docs/custom-skills/location-services-for-alexa-skills.html#configure-your-skill-to-use-location-services).
