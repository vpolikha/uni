#include <stdio.h>
#include <string.h>
#include <mpi.h>
#include <openssl/sha.h>

#define PASSWORD_LEN 5
#define TOTAL_COMBINATIONS 60466176

const char charset[] = "abcdefghijklmnopqrstuvwxyz0123456789";

void index_to_password(int index, char *password) {
    for (int i = PASSWORD_LEN - 1; i >= 0; i--) {
        password[i] = charset[index % 36];
        index /= 36;
    }
    password[PASSWORD_LEN] = '\0';
}

int main(int argc, char **argv) {
    int rank, size;
    unsigned char target[SHA256_DIGEST_LENGTH];

    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    if (rank == 0) {
        FILE *file = fopen("hash.txt", "r");
        char hash_hex[65];

        fscanf(file, "%64s", hash_hex);
        fclose(file);

        for (int i = 0; i < SHA256_DIGEST_LENGTH; i++)
            sscanf(hash_hex + i * 2, "%2hhx", &target[i]);
    }

    MPI_Bcast(target, SHA256_DIGEST_LENGTH,
              MPI_UNSIGNED_CHAR, 0, MPI_COMM_WORLD);

    int checked = 0;
    int found_index = TOTAL_COMBINATIONS;

    char password[PASSWORD_LEN + 1];
    unsigned char digest[SHA256_DIGEST_LENGTH];

    for (int i = rank; i < TOTAL_COMBINATIONS; i += size) {
        index_to_password(i, password);

        SHA256((unsigned char *)password, PASSWORD_LEN, digest);

        checked++;

        if (memcmp(digest, target, SHA256_DIGEST_LENGTH) == 0)
            found_index = i;
    }

    int total_checked;
    int global_found;

    MPI_Reduce(&checked, &total_checked, 1,
               MPI_INT, MPI_SUM, 0, MPI_COMM_WORLD);

    MPI_Reduce(&found_index, &global_found, 1,
               MPI_INT, MPI_MIN, 0, MPI_COMM_WORLD);

    if (rank == 0) {
        if (global_found != TOTAL_COMBINATIONS) {
            index_to_password(global_found, password);
            printf("Password found: %s\n", password);
        } else {
            printf("Password not found\n");
        }

        printf("Total checked: %d\n", total_checked);
    }

    MPI_Finalize();
    return 0;
}

