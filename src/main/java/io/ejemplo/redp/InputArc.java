package io.ejemplo.redp;

public class InputArc extends Arc {
    private final Place place;
    private final Transition transition;

    public InputArc(String id, Place place, Transition transition, int weight) {
        super(id, weight);
        this.place = place;
        this.transition = transition;
    }

    public Place getPlace() { return place; }
    public Transition getTransition() { return transition; }
}


