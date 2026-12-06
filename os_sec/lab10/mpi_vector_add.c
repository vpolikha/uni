#include <stdio.h>
#include <stdlib.h>
#include <mpi.h>

void check_for_error(int local_ok, char fname[], char message[], MPI_Comm comm);
void read_n(int* n_p, int* local_n_p, int my_rank, int comm_sz, MPI_Comm comm);
void allocate_vectors(double** local_x_pp, double** local_y_pp, double** local_z_pp, int local_n, MPI_Comm comm);
void read_vector(double local_a[], int local_n, int n, char vec_name[], int my_rank, MPI_Comm comm);
void print_vector(double local_b[], int local_n, int n, char title[], int my_rank, MPI_Comm comm);
void parallel_vector_sum(double local_x[], double local_y[], double local_z[], int local_n);

int main(void) {
    int n, local_n;
    int comm_sz, my_rank;
    double *local_x, *local_y, *local_z;
    MPI_Comm comm;

    MPI_Init(NULL, NULL);
    comm = MPI_COMM_WORLD;
    MPI_Comm_size(comm, &comm_sz);
    MPI_Comm_rank(comm, &my_rank);

    read_n(&n, &local_n, my_rank, comm_sz, comm);
    #  ifdef DEBUG
    printf("Proc %d > n = %d, local_n = %d\n", my_rank, n, local_n);
    #  endif
    allocate_vectors(&local_x, &local_y, &local_z, local_n, comm);

    read_vector(local_x, local_n, n, "x", my_rank, comm);
    print_vector(local_x, local_n, n, "x is", my_rank, comm);
    read_vector(local_y, local_n, n, "y", my_rank, comm);
    print_vector(local_y, local_n, n, "y is", my_rank, comm);

    parallel_vector_sum(local_x, local_y, local_z, local_n);
    print_vector(local_z, local_n, n, "The sum is", my_rank, comm);

    free(local_x);
    free(local_y);
    free(local_z);

    MPI_Finalize();

    return 0;
}

void check_for_error(
    int local_ok, 
    char fname[],
    char message[], 
    MPI_Comm comm
) {
    int ok;
    MPI_Allreduce(&local_ok, &ok, 1, MPI_INT, MPI_MIN, comm);

    if (ok == 0) {
        int my_rank;
        MPI_Comm_rank(comm, &my_rank);
        if (my_rank == 0) {
            fprintf(stderr, "Proc %d > In %s, %s\n", my_rank, fname, message);
            fflush(stderr);
        }
        MPI_Finalize();
        exit(-1);
    }
}

void read_n(
    int* n_p, 
    int* local_n_p, 
    int my_rank, 
    int comm_sz,
    MPI_Comm comm
) {
    int local_ok = 1;
    char *fname = "read_n";

    if (my_rank == 0) {
        printf("What's the order of the vectors?\n");
        scanf("%d", n_p);
    }

    MPI_Bcast(n_p, 1, MPI_INT, 0, comm);
    if (*n_p <= 0 || *n_p % comm_sz != 0) {
        local_ok = 0;
    }

    check_for_error(local_ok, fname, "n should be > 0 and evenly divisible by comm_sz", comm);
    *local_n_p = *n_p/comm_sz;
}

void allocate_vectors(
    double** local_x_pp, 
    double** local_y_pp,
    double** local_z_pp, 
    int local_n,
    MPI_Comm comm
) {
    int local_ok = 1;
    char* fname = "allocate_vectors";

    *local_x_pp = malloc(local_n*sizeof(double));
    *local_y_pp = malloc(local_n*sizeof(double));
    *local_z_pp = malloc(local_n*sizeof(double));

    if (*local_x_pp == NULL || *local_y_pp == NULL || *local_z_pp == NULL) {
        local_ok = 0;
    }

    check_for_error(local_ok, fname, "Can't allocate local vector(s)", comm);
}

void read_vector(
    double local_a[], 
    int local_n, 
    int n,
    char vec_name[],
    int my_rank, 
    MPI_Comm comm
) {
    double* a = NULL;
    int i;
    int local_ok = 1;
    char* fname = "read_vector";

    if (my_rank == 0) {
        a = malloc(n*sizeof(double));
        if (a == NULL) {
            local_ok = 0;
        }

        check_for_error(local_ok, fname, "Can't allocate temporary vector", comm);
        printf("Enter the vector %s\n", vec_name);
        for (i = 0; i < n; i++) {
            scanf("%lf", &a[i]);
        }

        MPI_Scatter(a, local_n, MPI_DOUBLE, local_a, local_n, MPI_DOUBLE, 0, comm);
        free(a);
    } else {
        check_for_error(local_ok, fname, "Can't allocate temporary vector", comm);
        MPI_Scatter(a, local_n, MPI_DOUBLE, local_a, local_n, MPI_DOUBLE, 0, comm);
    }
}

void print_vector(
    double local_b[], 
    int local_n, 
    int n, 
    char title[], 
    int my_rank,
    MPI_Comm comm
) {
    double* b = NULL;
    int i;
    int local_ok = 1;
    char* fname = "print_vector";

    if (my_rank == 0) {
        b = malloc(n*sizeof(double));
        if (b == NULL) local_ok = 0;
        check_for_error(local_ok, fname, "Can't allocate temporary vector", comm);
        MPI_Gather(local_b, local_n, MPI_DOUBLE, b, local_n, MPI_DOUBLE, 0, comm);
        printf("%s\n", title);
        for (i = 0; i < n; i++) {
            printf("%f ", b[i]);
        }
        printf("\n");
        free(b);
    } else {
        check_for_error(local_ok, fname, "Can't allocate temporary vector", comm);
        MPI_Gather(local_b, local_n, MPI_DOUBLE, b, local_n, MPI_DOUBLE, 0, comm);
   }
}

void parallel_vector_sum(
    double  local_x[], 
    double  local_y[], 
    double  local_z[], 
    int     local_n
) {
   int local_i;

   for (local_i = 0; local_i < local_n; local_i++) {
       local_z[local_i] = local_x[local_i] + local_y[local_i];
   }
}
