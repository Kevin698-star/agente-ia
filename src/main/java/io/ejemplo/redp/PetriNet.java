package io.ejemplo.redp;

import java.util.*;

public class PetriNet {
    private final Map<String, Place> places = new LinkedHashMap<>();
    private final Map<String, Transition> transitions = new LinkedHashMap<>();
    private final List<InputArc> inputArcs = new ArrayList<>();
    private final List<OutputArc> outputArcs = new ArrayList<>();

    public Place addPlace(String name, int tokens) {
        Place p = new Place(name, tokens);
        places.put(name, p);
        return p;
    }

    public Transition addTransition(String name) {
        Transition t = new Transition(name);
        transitions.put(name, t);
        return t;
    }

    public InputArc connectInput(String arcId, String placeName, String transitionName, int weight) {
        Place p = places.get(placeName);
        Transition t = transitions.get(transitionName);
        if (p == null || t == null) {
            throw new IllegalArgumentException("Lugar o transición inexistente");
        }
        InputArc a = new InputArc(arcId, p, t, weight);
        inputArcs.add(a);
        return a;
    }

    public OutputArc connectOutput(String arcId, String transitionName, String placeName, int weight) {
        Transition t = transitions.get(transitionName);
        Place p = places.get(placeName);
        if (p == null || t == null) {
            throw new IllegalArgumentException("Lugar o transición inexistente");
        }
        OutputArc a = new OutputArc(arcId, t, p, weight);
        outputArcs.add(a);
        return a;
    }

    public boolean isEnabled(String transitionName) {
        Transition t = transitions.get(transitionName);
        if (t == null) return false;
        for (InputArc a : inputArcs) {
            if (a.getTransition() == t && !a.getPlace().hasAtLeast(a.getWeight())) {
                return false;
            }
        }
        return true;
    }

    public void fire(String transitionName) {
        if (!isEnabled(transitionName)) {
            throw new IllegalStateException("Transición no habilitada: " + transitionName);
        }
        Transition t = transitions.get(transitionName);
        for (InputArc a : inputArcs) {
            if (a.getTransition() == t) {
                a.getPlace().removeTokens(a.getWeight());
            }
        }
        for (OutputArc a : outputArcs) {
            if (a.getTransition() == t) {
                a.getPlace().addTokens(a.getWeight());
            }
        }
    }
}


