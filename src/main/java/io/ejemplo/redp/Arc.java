package io.ejemplo.redp;

import java.util.Objects;

public abstract class Arc {
    private final String id;
    private final int weight;

    protected Arc(String id, int weight) {
        if (weight <= 0) {
            throw new IllegalArgumentException("peso debe ser > 0");
        }
        this.id = Objects.requireNonNull(id, "id");
        this.weight = weight;
    }

    public String getId() { return id; }
    public int getWeight() { return weight; }
}


