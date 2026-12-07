nclude <stdio.h>
#include <stdlib.h>
#include <mpi.h>

#define NUM_POINTS 10000000

int main(int argc, char **argv) {
    int rank, size;

    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    srand(rank);

    int local_inside = 0;

    for (int i = rank; i < NUM_POINTS; i += size) {
        double x = 2.0 * rand() / RAND_MAX - 1.0;
        double y = 2.0 * rand() / RAND_MAX - 1.0;

        if (x * x + y * y <= 1.0) {
            local_inside++;
        }
    }

    int total_inside = 0;

    MPI_Reduce(
        &local_inside,
        &total_inside,
        1,
        MPI_INT,
        MPI_SUM,
        0,
        MPI_COMM_WORLD
    );

    if (rank == 0) {
        double pi = 4.0 * total_inside / NUM_POINTS;

        printf("Total points: %d\n", NUM_POINTS);
        printf("Points inside circle: %d\n", total_inside);
        printf("Points outside circle: %d\n", NUM_POINTS - total_inside);
        printf("Estimated PI: %.10f\n", pi);
    }

    MPI_Finalize();
    return 0;
}

