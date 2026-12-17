package io.ejemplo.redp;

import java.util.Objects;

public class Place {
    private final String name;
    private int tokens;

    public Place(String name, int initialTokens) {
        if (initialTokens < 0) {
            throw new IllegalArgumentException("tokens iniciales negativos");
        }
        this.name = Objects.requireNonNull(name, "name");
        this.tokens = initialTokens;
    }

    public String getName() {
        return name;
    }

    public int getTokens() {
        return tokens;
    }

    public boolean hasAtLeast(int amount) {
        return tokens >= amount;
    }

    public void addTokens(int amount) {
        if (amount < 0) {
            throw new IllegalArgumentException("cantidad negativa");
        }
        tokens += amount;
    }

    public void removeTokens(int amount) {
        if (amount < 0) {
            throw new IllegalArgumentException("cantidad negativa");
        }
        if (amount > tokens) {
            throw new IllegalStateException("tokens insuficientes");
        }
        tokens -= amount;
    }
}

