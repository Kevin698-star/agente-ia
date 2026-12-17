package io.ejemplo.redp;

public class Main {
    public static void main(String[] args) {
        System.out.println("Red de Petri - Demo");
        PetriNet net = new PetriNet();
        net.addPlace("P0", 1);
        net.addPlace("P1", 0);
        net.addTransition("T0");
        net.connectInput("A_in", "P0", "T0", 1);
        net.connectOutput("A_out", "T0", "P1", 1);

        System.out.println("P0 tokens iniciales: " + net.isEnabled("T0"));
        if (net.isEnabled("T0")) {
            net.fire("T0");
            System.out.println("Disparo realizado.");
        }
    }
}

