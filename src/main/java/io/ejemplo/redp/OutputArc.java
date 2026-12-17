package io.ejemplo.redp;

public class OutputArc extends Arc {
    private final Transition transition;
    private final Place place;

    public OutputArc(String id, Transition transition, Place place, int weight) {
        super(id, weight);
        this.transition = transition;
        this.place = place;
    }

    public Transition getTransition() { return transition; }
    public Place getPlace() { return place; }
}


